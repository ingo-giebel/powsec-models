---
title: "PoW Security Models second program for Round 20 coupled cyclic neural policies"
document_type: "readme"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for Round 20 coupled cyclic neural policies

**The negative primary verdict stands.** On the known 2020-01-02 through 2026-12-23 history, the three coupled policies ended at USD 135,602.77, 108,686.39 and 236,440.16 from USD 100,000. All beat NN1-only at lag zero and on mean delayed wealth; none beat passive BTC (USD 660,730.79 at lag zero, USD 615,798.00 mean). No primary comparison survived Holm adjustment. This is a reproduction, not a new holdout.

This independent counter-read targets [Round 20](../../round-20-coupled-rust/README.md) at `23037c500071939b6d983c46ab31c43ca7d4cc9b`. [recalc20.py](recalc20.py) imports no author analysis module. It rebuilds the market data, calls the actual safe-Rust learner and independently reconstructs units, decisions from scores, feedback triggers, benchmarks and statistics. The engine is replayed, **not** reimplemented. [recalc20.json](recalc20.json) records the full audit, [HASHES.txt](HASHES.txt) seals both files, and [CHANGELOG.md](CHANGELOG.md) records the change.

## 1. Reproduction

`recalc20.py` pins the exact SHA-256 digests of the five safe-Rust source files (`coupled_nn.rs`, `coupled_nn_config.rs`, `coupled_nn_data.rs`, `coupled_nn_graph.rs`, and `rng.rs`) reviewed at commit `6258ac0` (`6258ac0cf210e7ddbfb82d5c655d1217211b6b77`). Later revisions changed `coupled_nn.rs` and `coupled_nn_graph.rs` (architecture-snapshot extraction, opt-in pruning constraints and further tests), so their digests at the current revision no longer match the pins, while the sealed recalculation and its [HASHES.txt](HASHES.txt) are unchanged. Run `recalc20.py` therefore in a clean clone checked out at `6258ac0` with Python 3.14 and NumPy. Both offline invocations check the nine original seals, policy, fixture bytes, reviewed Rust sources, 63 stored receipts, statistical arithmetic, mathematical examples and published verdict. They do not read a data-root variable or run Cargo.

```sh
set -e
git clone https://github.com/ingo-giebel/powsec-models.git replay-r20
cd replay-r20
git checkout 6258ac0
check=research/checks/round-20-second-program
env -u POWSEC_DATA_ROOT python3.14 "$check/recalc20.py"
python3.14 "$check/recalc20.py" --check
(cd "$check" && shasum -a 256 -c HASHES.txt)
```

For raw replay in that `6258ac0` checkout, set `DATA` to the authorized local archive containing the 18 files listed under `sources.inputs_sha256` in [results20.json](../../round-20-coupled-rust/results20.json). Use NumPy 2.5.5, pandas 3.1.2 and the locked Rust workspace. The dated Round 7 pickle is checked against an independent pinned digest before decoding. No prices or daily calls are redistributed here.

```sh
work=$(mktemp -d)
TMPDIR="$work" CARGO_TARGET_DIR="$work/target" python3.14 "$check/recalc20.py" \
  --data-dir "$DATA" --output "$work/recalc20.json"
cmp "$work/recalc20.json" "$check/recalc20.json"
```

The full mode builds `powsec-cli` with `--locked --release`, repeats the small fixture and executes 21 policies for each seed. Temporary panels and traces stay outside Git. Byte comparisons are intentionally strict: embedded target triple, compiler arithmetic, serialization and package versions can matter. The report excludes timings, absolute paths and temporary names. A passing offline run alone does not certify fresh raw replay.

## 2. Independent numerical results

All 9 original seals, 18 input digests, 7 reconstructed panel digests and 63 complete Rust output digests matched. The program also compared parsed receipt fields, including cycles, mean residuals and state hashes, to [topology20.json](../../round-20-coupled-rust/topology20.json). All 103,761 Rust test records were checked. Table 1 gives conservative upper bounds on absolute discrepancies. The JSON gives unrounded maxima.

**Table 1.** Maximum discrepancies between independent calculations and the reference or alternative calculation.

| Quantity | Absolute bound |
|---|---:|
| Overnight, fee retention and intraday factors per Rust record | 0 |
| Daily wealth / terminal wealth | USD 2.57e-8 / 1.59e-8 |
| Six delay terminals / their mean | USD 2.45e-8 / 1.03e-8 |
| Four fee-stress terminals | USD 3.17e-8 |
| Drawdown / annualized Sharpe | 3.89e-15 / 1.80e-13 |
| Ridge validation wealth | USD 2.62e-10 |
| Compounded close ratio / compensated BTC proxy mark | 2.23e-16 / USD 5.83e-11 |
| One-day relative utility / Bellman Q | 3.68e-16 / 5.56e-16 |
| Bootstrap log interval endpoints / annual attribution | 1.56e-14 / 9.91e-14 |
| Raw and adjusted probabilities / both cutoff prefix deltas | 0 / USD 0 |

**Ledger.** On a change, sell the previous quantity at the morning mark, pay the old asset fee, pay the new asset fee and buy the new units. Otherwise carry the same units without fees. Multiply by the evening mark. This tests the Rust factor ledger without deriving the inventory from Rust wealth. BTC, equity and fixed-income one-way fees are 20, 5 and 2 bps. The zero-return BTC-to-equity example reaches USD 99,550.5998 within USD 1.46e-11, with zero prefix change under alternative third steps. Delays 0–5 shift recorded targets, filling initial dates with the bill sleeve; they do not retrain the policy or regenerate portfolio feedback. Fee stresses 0, 1, 2.5 and 5 likewise hold calls fixed.

The additional ledgers cover BTC, URTH, BIL, SHY, uninvested cash, prior-close MA200 and both Ridge-756 decisions. A separate rolling 1,824-column design and dual projection reproduce all five validation wealths. Penalties 100, 1,000, 10,000 and 100,000 tie; first maximum selects 100. The separate hysteresis network was not refit. It is not one of the 63 Rust runs.

**Inference.** The paired rotations recompute entry and transition costs for all 1,753 nonzero rotations per seed against NN1-only. The block tests use paired daily log gains over fixed random cyclic, resampled by circular prefix sums, centered under the null, 4,000 draws per length. Random paths match the exact number of switches, not dollar turnover or fees. A single PCG64 stream seeded with 20 advances through both bootstraps and 10,000 traders per seed. The tests use lag zero; lag means are a separate wealth gate. Table 2 reports upper tails including the observed draw. Only the first three columns after the seed enter the joint nine-test Holm family.

**Table 2.** Recomputed probabilities, rounded to six places.

| Seed | Shift | Block 21 | Random | Block 63 sensitivity |
|---|---:|---:|---:|---:|
| 01 | 0.403649 | 0.313672 | 0.683932 | 0.314671 |
| 02 | 0.632269 | 0.675581 | 0.422458 | 0.650087 |
| 03 | 0.587229 | 0.087728 | 0.412459 | 0.108973 |

The smallest adjusted probability is 0.7895526118470383 (seed 03, block 21); the other eight equal 1. The script checks [controls20.json](../../round-20-coupled-rust/controls20.json) and the displayed rounding in [results20.txt](../../round-20-coupled-rust/results20.txt).

## 3. Data and causal limits

1. **Complete returns do not mean unmasked inputs.** The SPY calendar plus anchor has 4,523 rows, with 1,258 primary, 2,012 early sensitivity and 1,754 test sessions. All 756 separate return impulses enter one of `[1,1,1,1,1,1,5,10,15,21,42,63,84,126,132,252]` once at mean weight `1/L`. All primary decisions have 757 closing levels. The first history starts **2011-12-28**, not 2012: three MSCI index levels, eight adjusted SPY bridge levels and 746 adjusted URTH levels. Three early BTC rows lack intraday data; the first history also has one zero-volume session and absent attention columns. Only 496 primary windows have all volume features available and **none** has all auxiliary values. Availability and age channels remain in the primary input. A complete unmasked feature panel would be an overstatement.
2. **Sources and execution.** Equity IDs 1/2/3 separate the price index, SPY bridge and URTH from 2012-01-13. Volume remains SPY throughout. Fixed-income IDs 1/2 separate adjusted BIL and SHY; 0 marks the anchor, not cash. Cash has no positions, earnings or fees. BTC IDs 0/1/2/3 distinguish missing, dated close, five-minute and hourly sources. The replay covers 1,575,360 five-minute bars, 114,387 with zero volume. Each proxy is `sum(((H+L+C)/3)*volume)/sum(volume)` over 12 bars, not tick VWAP. Empty windows use 59 morning and 71 evening standard marks before test; three empty UTC-day proxies remain missing. The final session uses hourly data starting 10:00 ET. A 09:30 timestamp denotes a window start, not a price known then.
3. **Clocks and truncation.** Prior UTC-day completion precedes 09:29 ET decision, 09:30 start and 13:00 or 16:00 maturity; previous maturity never exceeds the next information cutoff. Historical training ends on 2019-12-31. Close ratios retain overnight exposure over 822 multi-day gaps, including weekends. Both 2021-12-31 (505 test sessions) and 2022-12-30 (756) survive independent truncation and future corruption. Panel bytes, independent feature prefixes, Rust cycles, pre-test hashes and complete Rust records agree through each cutoff on every seed. Corruption changes 140–305 later decisions per comparison, with maximum wealth deviations from USD 134,323 to 5,436,384. The feature hashes are the second program's, not an exported Rust tensor. The experiment perturbs dated observations, including some **after** alignment or adjustment; it cannot detect revisions already embedded in adjusted prices, macro archives or historical features. It does not establish tradability or vintage integrity.

## 4. Code against plan

The reference is [PLAN.txt](../../round-20-coupled-rust/PLAN.txt), the [policy](../../../configuration/coupled-nn-policy.json) and the [Rust core](../../../programs/rust/powsec-core/src/coupled_nn.rs) reviewed at commit `6258ac0` (`6258ac0cf210e7ddbfb82d5c655d1217211b6b77`). Source pins deliberately require running the sealed script at `6258ac0` (section 1) unless a renewed review updates the seals.

### Coupling and teachers

Five floor-divided blocks produce **four** prediction folds, not five fitted predictions. The first 251 primary sessions initialize the walk. The fit excludes the five sessions immediately before the forecast block; it has no future-side embargo because there are no later training rows in that fit. Table 3 gives inclusive dates. The JSON also includes all early sensitivity boundaries. The `scale_10k_1m` run (`run20.py:58-75`) does not isolate network size alone: it overrides thirteen settings simultaneously relative to `configuration/coupled-nn-policy.json` (`nn1_initial_neurons` 512 to 10,000, `nn1_initial_synapses` 28,672 to 1,000,000, `nn2_initial_neurons` 128 to 1,024, `nn2_initial_synapses` 4,096 to 65,536, `growth_edges_per_direction` 16 to 48, `target_total_activation` 24.0 to 100.0, `nn2_target_total_activation` 6.0 to 10.24, `initial_weight_scale` 0.05 to 0.025, `nn1_learning_rate` 0.02 to 0.004, `nn2_learning_rate` 0.1 to 0.02, `train_cycles` 4 to 2, `oof_folds` 5 to 3, and `almeida_pineda_eval_samples` 32 to 16).

**Table 3.** Primary expanding NN1 prefixes and the 1,007 NN2 input sessions.

| Fit count | Last fit label | Embargo | Prediction interval |
|---:|---|---|---|
| 246 | 2015-12-22 | 2015-12-23 to 2015-12-30 | 2015-12-31 to 2016-12-29 |
| 498 | 2016-12-21 | 2016-12-22 to 2016-12-29 | 2016-12-30 to 2017-12-28 |
| 749 | 2017-12-20 | 2017-12-21 to 2017-12-28 | 2017-12-29 to 2018-12-31 |
| 1,001 | 2018-12-21 | 2018-12-24 to 2018-12-31 | 2019-01-02 to 2019-12-31 |

**No NN1 fit label crosses its fit cutoff.** NN1 learns market targets anchored to bills, not the NN2 portfolio. NN2 learns on chronological concatenated predictions. Its one-day advantage is `log(V_end(action)/V_end(HOLD))`; the old overnight cancels. Initially the comparison is to entering bills from cash. The Bellman variant compares with remaining in the current asset for the first step, then optimizing. It adds log fee retention, intraday log return and, except at horizon end, **undiscounted** next overnight plus `0.95 * V_next`, capped at 21 sessions. The independent forward maximization and backward recursion agree on all 9,063 training Q entries, with exhaustive enumeration of 243 short fixture paths per starting position.

**The multi-day teacher is not clipped to internal fold ends.** Despite the function comment about fold boundaries, the supplied slice is the whole concatenated NN2 training suffix. Sixty starts span internal boundaries; clipping separately changes Q on all 60 days and eight maximizing state/action choices. This is a qualification to fold isolation, **not** evidence of test leakage. No teacher uses a post-2019 training label. Online feedback uses the single-day teacher even for the Bellman variant. The CLI does not export training Q tensors; this check validates the recurrence and its scope, not each internal Rust tensor directly.

### Online updates and settlement

- Both decisions precede realized outcomes. Pending feedback is applied before the following forecast, never before its own decision. `last_update` records the preceding eligible `times[3]`; ordering also depends on the panel parser's cross-row check. The final pending example is not applied. With zero learning scale, the pre/post state SHA-256 values match. The digest includes topology, weights, thresholds, ages, IDs and sample count, not transient activations, RNG state or ledger. It does not prove complete object immutability.
- `LossOnly` queues **every** day, not only losing trades: 1,753 updates per seed versus zero frozen. Both stay in BIL because no asset advantage clears `2/10000 × 20 = 0.004`; their largest advantage is below 0.000556. Relative regret also responds to missed upside and gates learning on mistakes. It applies 1,124/1,144/1,095 updates, crossing the gate for 165/568/143 switches. These are observed score paths, not a claim that learning guarantees switching.
- Synchronous buffered ReLU updates check hidden and output residuals and then period-two recurrence. NN2 sees tick fraction, output residual and unsettled indicator. Either unsettled network can force HOLD; there were no test fallbacks. NN1-only still settles NN2 and shares this guard. The fixed random reservoir matches initial size, not post-growth size; readouts still learn.
- `row_l1_contraction` caps the absolute **hidden-source** row sum at 0.85, not input weights. It shares unit activation scaling with `unnormalized`. NN1 forecasts match, but NN2 score vectors differ on all 1,754 dates per seed, by at most 4.653e-6, 2.011e-6 and 4.366e-6 in the serialized outputs. No selected target changes. This explains the identical USD 51,550.84 / 281,542.18 / 183,065.41 terminals without assuming identical models or an unused cap.

### Rust safety, memory and gradients

The core and CLI inherit `unsafe_code = "forbid"`. The policy exposes the learner tuning parameters. This is not a literal absence of constants: output dimensions, role IDs, fold/cycle stride, unit conversions and numerical divergence guards are in code. The published material does not independently establish the nested selection history of all neural hyperparameters: archived nested pre-2020 validation receipts (`results20.json`, `run20.py`) cover only the Ridge (`alpha` grid) and PyTorch `STATEFUL_HYSTERESIS_NET` (`(hidden, lr, lam_dd)` grid) comparators, whereas the Rust neural capacity budgets, tick caps, and learning rates in `configuration/coupled-nn-policy.json` were fixed before the holdout run without an archived nested search receipt (see [Round 20 amendments](../../round-20-coupled-rust/AMENDMENTS.txt)). [rng.rs](../../../programs/rust/powsec-core/src/rng.rs) derives ChaCha20 keys from SHA-256 of a versioned prefix, seed and little-endian network, fold and role IDs. Roles 1/2/3 separate topology and growth, weights, and sample order including permutations. Ninety example preimages give distinct keys. The graph receipts check births, grace protection, cyclicity and input/output reachability.

**Forward bytes are accurate for vector lengths, not peak memory.** For hidden count `H`, inputs `I`, outputs `O` and sparse edges `E`, the [graph](../../../programs/rust/powsec-core/src/coupled_nn_graph.rs) counts `8(H+1) + 6E + 8HO + 41H + 12I` bytes. Sources are `u16`, weights `f32`, row starts and ages 64-bit `usize`, IDs `u64` and active masks one byte each. No persistent graph vector is omitted. The two graphs live in `Pair`. Totals are 258,488 / 258,488 / 258,183 B primary and 7,087,139 / 7,089,362 / 7,092,429 B scale against 16,777,216 B. This excludes vector slack, headers, RNGs, policy, datasets, transient buffers and training work, so it is not proof of cache residency.

**Separate adjoint metadata understates the solve.** It reports three hidden `f64` arrays, but `direct`, `z`, `next_z` and `g_tilde` require four; the returned sparse gradient adds `8E`. For seed 01 scale NN1, this means 330,880 rather than 248,160 B, plus 7,249,552 B for the gradient. These are allocation payloads, not measured peak RSS. The forward totals exclude the adjoint altogether.

For leak `a`, recurrent matrix `W`, pre-normalization positive part `u`, sum `S`, target `A`, normalized hidden vector `h` and active mask `D`, write `B=(1-a)I+aW`. The transpose of the normalized ReLU derivative applied to `v` is:

- saturating divisive: `G(v)=D(v-1(hᵀv)/A)/(1+S/A)`;
- constant sum: `G(v)=D(Av-1(hᵀv))/(S+epsilon)`;
- row-capped and plain: `G(v)=Dv`.

Thus `Jᵀv=BᵀG(v)` and `(I-Jᵀ)z=W_outᵀe` for target-minus-output error. The ascent contribution on a sparse edge is `a G(z)_post × state_pre`. A small independent dense solve, 64 iterations and central differences check all four modes (maximum gradient difference below 2.35e-10). The derivative is exact on a fixed active set at equilibrium; Rust evaluates a tolerance-limited iterative diagnostic on settled samples. Its comparison with local feedback alignment omits decay and does not replace the actual training rule.
