---
title: "PoW Security Models Round 20 coupled networks"
document_type: "readme"
status: "current"
version: "0.2.5"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 20 coupled networks

**The coupled cyclic dual-NN policy did not pass.** Relative to Wave-1's 4-tick constant-sum prototype (`0.0%` settled), the Wave-2 specification applied saturating divisive normalization (`u / (1 + sum / A)`), a 32-tick cap, purged expanding walk-forward out-of-fold (OOF) NN1-to-NN2 coupling, and regularized capacity fixed prior to the holdout run (see [AMENDMENTS.txt](AMENDMENTS.txt) for pre-2020 selection scope and scale-run overrides). With the 32-tick cap, every tested variant settles on every test day. Among all four settling variants, including the one without normalization, saturating divisive normalization settles faster, because it needs the fewest ticks. Across all tested variants there were `0` limit-cycle oscillations and `0` unsettled `HOLD` fallbacks, and mistake-gated online updates enabled `165`, `568`, and `143` switches across seeds `01`, `02`, and `03`. On the **known historical evaluation path** (`2020-01-02` through `2026-12-23`, previously examined in Rounds 1–17 and therefore not blind out-of-sample evidence), `$100,000` ended at `$135,603`, `$108,686`, and `$236,440` (`-40.17%`, `-50.22%`, and `-30.90%` maximum drawdown). Although all three seeds beat NN1-only argmax (`$45,639`, `$91,300`, `$129,807`), all finished far below passive Bitcoin (`$660,731`) and the 200-session BTC/BIL moving-average rule (`$626,864`), none cleared joint Holm significance across the pre-specified 9-test family (`Holm p = 0.7896–1.0000`), and both permuted training targets (`$113,605`, `$200,345`, `$228,511`) and mask+age+source-ID-only runs (`$145,121`, `$123,054`, `$279,566`) achieved comparable wealth. These are historical simulations, not blind evidence or investment advice.

## 1. Per-Seed Results Across Variants and Mandatory Baselines

Archived nested pre-2020 hyperparameter selection receipts (`train 2015-01-02..2017-12-29`, `validate 2018-01-02..2019-12-31`, `label_maturity_ts <= 2019-12-31`) exist in [results20.json](results20.json) (`run20.py:302-364`, `:477-499`) only for the matched 756-day Ridge (`alpha` grid) and PyTorch `STATEFUL_HYSTERESIS_NET` (`(hidden, lr, lam_dd)` grid) comparators; the Rust neural capacity budgets, tick caps, and learning rates in [configuration/coupled-nn-policy.json](../../configuration/coupled-nn-policy.json) were fixed prior to evaluating `2020–2026` without an archived nested search receipt ([AMENDMENTS.txt](AMENDMENTS.txt)). In `run20.py:471-473`, the PyTorch `STATEFUL_HYSTERESIS_NET` baseline receives its own drifted fractional softmax target weights (`gross = w_t * (1 + R_eval[t]); w_prev = gross / gross.sum()`) as the previous position input during evaluation while the scored ledger holds a single discrete asset (`argmax(w_t)`). The three seeds repeat the indicated hexadecimal byte 32 times (`01`, `02`, `03`).

**Table 1.** Per-seed terminal net wealth (USD from `$100,000`), maximum drawdown, switches, mean `0–5` session fixed-call lag wealth, and settling rates on `2020-01-02` through `2026-12-23`.

| Variant / Comparator | Seed `01` End / MaxDD / Sw | Seed `02` End / MaxDD / Sw | Seed `03` End / MaxDD / Sw | Settled (NN1/NN2) |
|---|---:|---:|---:|---:|
| **Coupled Primary (`saturating_divisive`, 2015 OOF)** | `$135,603` / `-40.2%` / `165` | `$108,686` / `-50.2%` / `568` | `$236,440` / `-30.9%` / `143` | `100.0% / 100.0%` |
| Frozen test (`kappa = 0`, zero mutation) | `$121,085` / `-0.2%` / `0` | `$121,085` / `-0.2%` / `0` | `$121,085` / `-0.2%` / `0` | `100.0% / 100.0%` |
| Online loss-only (`kappa = 0.1`, unconditional) | `$121,085` / `-0.2%` / `0` | `$121,085` / `-0.2%` / `0` | `$121,085` / `-0.2%` / `0` | `100.0% / 100.0%` |
| Constant-sum normalization (ablation) | `$230,358` / `-68.6%` / `669` | `$128,368` / `-78.0%` / `567` | `$332,177` / `-51.8%` / `620` | `100.0% / 100.0%` |
| Row-$L_1$ contraction (`rho = 0.85`, reference) | `$51,551` / `-89.3%` / `623` | `$281,542` / `-54.3%` / `601` | `$183,065` / `-64.2%` / `518` | `100.0% / 100.0%` |
| Multi-day Bellman DP teacher (`gamma=0.95, H=21`) | `$227,409` / `-57.3%` / `743` | `$75,345` / `-51.2%` / `634` | `$278,807` / `-55.9%` / `511` | `100.0% / 100.0%` |
| Fixed random cyclic network (equal size, no growth) | `$103,509` / `-44.2%` / `306` | `$137,025` / `-24.8%` / `235` | `$103,483` / `-45.3%` / `145` | `100.0% / 100.0%` |
| Permuted training targets (Stream 3 control) | `$113,605` / `-33.0%` / `104` | `$200,345` / `-75.7%` / `721` | `$228,511` / `-37.3%` / `318` | `100.0% / 100.0%` |
| NN1-only argmax (`naive`) | `$45,639` / `-66.2%` / `735` | `$91,300` / `-54.4%` / `723` | `$129,807` / `-59.7%` / `769` | `100.0% / 100.0%` |
| No OOF ablation (`oof_folds = 0`) | `$151,740` / `-35.8%` / `204` | `$139,471` / `-35.0%` / `389` | `$222,995` / `-28.7%` / `142` | `100.0% / 100.0%` |
| `2012..2019` masked window sensitivity | `$73,416` / `-52.9%` / `364` | `$107,103` / `-44.1%` / `412` | `$103,760` / `-59.4%` / `501` | `100.0% / 100.0%` |
| Mask + age + source-ID only (`2012..2019`) | `$120,284` / `-27.7%` / `391` | `$85,070` / `-52.5%` / `364` | `$233,953` / `-31.2%` / `496` | `100.0% / 100.0%` |
| Mask + age + source-ID only (`2015..2019`) | `$145,121` / `-44.1%` / `173` | `$123,054` / `-39.9%` / `581` | `$279,566` / `-40.4%` / `131` | `100.0% / 100.0%` |
| Standard BTC open/close | `$123,186` / `-46.0%` / `111` | `$73,522` / `-52.8%` / `607` | `$70,197` / `-46.7%` / `651` | `100.0% / 100.0%` |
| SHY in bond slot | `$109,894` / `-41.1%` / `188` | `$131,139` / `-42.6%` / `476` | `$249,515` / `-32.0%` / `108` | `100.0% / 100.0%` |
| Scale benchmark (`10k` hidden / `1M` synapses; 13 overrides) | `$121,085` / `-0.2%` / `0` | `$121,085` / `-0.2%` / `0` | `$121,085` / `-0.2%` / `0` | `100.0% / 100.0%` |
| `STATEFUL_HYSTERESIS_NET` (PyTorch, same panel) | `$116,852` / `-50.9%` / `178` | `$149,631` / `-57.5%` / `159` | `$141,835` / `-50.9%` / `66` | n/a |
| Ridge-756 cost-aware (`alpha = 100`, deterministic) | `$94,415` / `-77.7%` / `256` | (identical) | (identical) | n/a |
| Ridge-756 unconstrained argmax (deterministic) | `$56,315` / `-76.0%` / `336` | (identical) | (identical) | n/a |
| Passive `BTC` / `URTH_MSCI` / `BIL` / `SHY` / `Cash` | `BTC $660,731` (`-76.5%`) | `URTH $223,184` (`-34.0%`) | `BIL $121,085` / `SHY $113,286` / `Cash $100,000` | n/a |
| `MA200` (BTC vs BIL, `56` switches) | `$626,864` / `-66.5%` / `56` | (deterministic) | (deterministic) | n/a |

**Cost-multiplier sensitivity (`0x / 1x / 2.5x / 5x` fixed-call stress):**
- Coupled Primary: Seed `01` `$175,584 / $135,603 / $91,969 / $48,060`; Seed `02` `$188,922 / $108,686 / $47,378 / $11,842`; Seed `03` `$305,849 / $236,440 / $160,591 / $84,113`.
- Bellman DP teacher: Seed `01` `$1,239,734 / $227,409 / $17,772 / $250`; Seed `02` `$332,284 / $75,345 / $8,095 / $194`; Seed `03` `$918,075 / $278,807 / $46,474 / $2,321` (illustrating severe fee sensitivity at `511–743` switches despite strong zero-cost returns).
- Frozen (`kappa = 0`): `$121,109 / $121,085 / $121,049 / $120,988` across all three seeds (zero switches).
- Execution-delay means (`0–5` sessions): Coupled Primary `$128,536`, `$78,928`, and `$124,389` vs NN1-only `$46,603`, `$75,137`, and `$80,442`, and `STATEFUL_HYSTERESIS_NET` `$171,237`, `$170,952`, and `$186,492`.

**Pre-specified 9-test primary family with joint Holm correction (`alpha = 0.05`):**
1. Exact paired circular shifts (`full` vs `naive`, `1,753` nonzero shifts): unadjusted `p = 0.4036`, `0.6323`, `0.5872` (Holm `1.0000`, `1.0000`, `1.0000`).
2. Paired circular time-block bootstrap (`full` vs `fixed_random_cyclic`, `B = 4,000`, block length `L = 21` sessions): observed log wealth diffs `+0.2701`, `-0.2317`, `+0.8263`; `95%` CIs `[-0.8021, +1.4027]`, `[-1.2604, +0.9141]`, `[-0.4112, +2.0474]`; unadjusted `p = 0.3137`, `0.6756`, `0.0877` (Holm `1.0000`, `1.0000`, `0.7896`). Quarterly block-length sensitivity (`L = 63` sessions): unadjusted `p = 0.3147`, `0.6501`, `0.1090`.
3. Turnover-matched random traders (`10,000` independent traders, PCG64 seed 20): unadjusted `p = 0.6839`, `0.4225`, `0.4125` (Holm `1.0000`, `1.0000`, `1.0000`).

**Key diagnostic finding on online adaptation (`kappa > 0` vs `kappa = 0`):** Frozen (`kappa = 0`, verified zero parameter/topology mutation via identical `model_state_sha256_pre_test == model_state_sha256_post_test` and `0` updates) and unconditional `online_loss_only` both held BIL throughout (`0` switches). Switching in `full` emerged only under test-time symmetric relative-to-HOLD regret updates (`kappa = 0.1`), which also triggered switching under `permuted_targets` and `mask_only_2015`. Thus active turnover did not reflect robust learned pre-2020 market structure.

## 2. Cyclic Settling, Almeida-Pineda Alignment, and L2 Cache Footprint

The [configuration](../../configuration/coupled-nn-policy.json) (`schema_version: "0.2.0"`) sets all graph dimensions, propagation modes, grace periods, OOF folds, teacher rules, and L2 cache budgets with zero hard-coded tuning constants. The [safe-Rust engine](../../programs/rust/powsec-core/src/coupled_nn_graph.rs) (`unsafe_code = "forbid"`) uses three FIPS 180-4 SHA-256 domain-separated `ChaCha20Rng` streams (`TopologyAndGrowth`, `InitialWeights`, `SampleOrder`), `u16`-indexed incoming CSR rows (`6` bytes per sparse synapse: `u16` source + `f32` weight, enforcing `inputs + max_hidden <= 65,535`), newborn `grace_cycles = 1`, directed cyclicity peeling, and a default prune quota of `2.5%` of all sparse synapses (drawn from non-grace synapses). Default `Graph::prune()` protects input and output node indices from deletion and reports—rather than enforces—input/output reachability (`100%` of surviving hidden neurons were verified post hoc as cyclic, input-reachable, and output-reachable across all published primary runs; opt-in protected-input and reachability-enforcing pruning controls now live in `coupled_nn_graph.rs` without altering sealed Round 20 behavior).

**Three-seed architecture snapshot disclosures (`paper/figures/coupled-nn-snapshots.json`):**
- **Lost holding, drawdown, and diagnostic inputs in `NN2`:** Because pre-2020 training remained in Treasury bills (`pos_weight_bil = 1`) and `NN1` always settled, utility-ranked pruning (`|w_ij| * mean_activity(pre)`) disconnected zero-activity channels by `Cycle 4` across every published seed (and test-time online updates never regrow synapses):
  - Seed `01`: zero outgoing synapses from `pos_weight_btc` (`26 -> 0`), `pos_weight_msci` (`19 -> 0`), `portfolio_drawdown` (`31 -> 0`), and `nn1_residual` (`23 -> 0`), with one synapse each left on `smoothed_turnover` (`22 -> 1`) and `nn1_unsettled_flag` (`22 -> 1`) (`pos_weight_bil`: `16 -> 16`).
  - Seed `02`: zero outgoing synapses from `pos_weight_btc` (`15 -> 0`), `portfolio_drawdown` (`19 -> 0`), `nn1_residual` (`24 -> 0`), and `nn1_unsettled_flag` (`30 -> 0`), with near-zero connectivity on `pos_weight_msci` (`20 -> 1`) and `smoothed_turnover` (`37 -> 2`) (`pos_weight_bil`: `34 -> 35`).
  - Seed `03`: zero outgoing synapses from `pos_weight_btc` (`26 -> 0`), `pos_weight_msci` (`25 -> 0`), `smoothed_turnover` (`28 -> 0`), `nn1_residual` (`27 -> 0`), and `nn1_unsettled_flag` (`30 -> 0`), with one synapse left on `portfolio_drawdown` (`28 -> 1`) (`pos_weight_bil`: `22 -> 24`).
- **Measured `NN1` metadata weight share vs. drive share:** The `1,056` mask, age, and source-ID channels (`I5`) comprise `57.9%` (`1,056 / 1,824`) of all `NN1` inputs. Training *reduced* their synapses and absolute input-weight share in every seed: `10,841 -> 8,881` synapses and `58.1% -> 52.3%` weight share in seed `01` (`10,967 -> 9,028`, `57.9% -> 52.2%` in seed `02`; `10,777 -> 8,845`, `57.6% -> 52.1%` in seed `03`), leaving `I5` with the lowest trained mean absolute weight per channel (`0.194`–`0.195` vs. `0.225`–`0.272` across `I1`–`I4`). The `89.5%` / `89.7%` / `89.9%` test-time `|w * x|` drive share reflects input scale rather than learned weight increase.
- **Thirteen changed settings in `scale_10k_1m` (`run20.py:58-75`):** Relative to `configuration/coupled-nn-policy.json`, the scale run overrides thirteen parameters simultaneously and therefore does not isolate network size alone: `nn1_initial_neurons` (`512 -> 10,000`), `nn1_initial_synapses` (`28,672 -> 1,000,000`), `nn2_initial_neurons` (`128 -> 1,024`), `nn2_initial_synapses` (`4,096 -> 65,536`), `growth_edges_per_direction` (`16 -> 48`), `target_total_activation` (`24.0 -> 100.0`), `nn2_target_total_activation` (`6.0 -> 10.24`), `initial_weight_scale` (`0.05 -> 0.025`), `nn1_learning_rate` (`0.02 -> 0.004`, `5x` smaller), `nn2_learning_rate` (`0.1 -> 0.02`, `5x` smaller), `train_cycles` (`4 -> 2`), `oof_folds` (`5 -> 3`), and `almeida_pineda_eval_samples` (`32 -> 16`).

**Table 2.** Cyclic settling convergence and exact Almeida-Pineda equilibrium gradient cosine alignment (`32` settled test sessions per seed; `16` at `10k/1M` scale; zero transpose-CSR memory).

| Regime | Mean Ticks (NN1 / NN2) | Settled Rate | Oscillations | NN1 AP Cosine (mean across seeds) | NN2 AP Cosine (mean across seeds) | Adjoint Conv. (mean of both networks) |
|---|---:|---:|---:|---:|---:|---:|
| `saturating_divisive` (Primary `512/128`) | `4.00 / 4.00` | `100.0% / 100.0%` | `0 / 0` | `+0.0209`, `+0.0028`, `-0.0051` | `-0.1072`, `-0.0990`, `-0.0443` | `32/32` (`~2.9` ticks) |
| `saturating_divisive` (`scale_10k_1m`) | `3.00 / 3.00` | `100.0% / 100.0%` | `0 / 0` | `+0.0207`, `+0.0114`, `+0.0168` | `+0.0404`, `-0.0468`, `+0.0189` | `16/16` (`~2.2` ticks) |
| `constant_sum` (Ablation `512/128`) | `7.32 / 5.65` | `100.0% / 100.0%` | `0 / 0` | `-0.1273`, `-0.1602`, `-0.1993` | `-0.1863`, `-0.1518`, `-0.1277` | `32/32` (`~5.6` ticks) |
| `row_l1_contraction` (`rho=0.85`, Ref.) | `8.00 / 7.08` | `100.0% / 100.0%` | `0 / 0` | `-0.1293`, `-0.1608`, `-0.1718` | `-0.2039`, `-0.1234`, `-0.2665` | `32/32` (`~5.5` ticks) |

Empirical Almeida-Pineda verification reveals that `saturating_divisive` settles in fewer ticks (mean `NN1` / `NN2` `4.00 / 4.00`, or `3.00 / 3.00` at `10k/1M`, against `7.32 / 5.65` for `constant_sum` and `8.00 / 7.08` for `row_l1_contraction`) and shows less negative alignment (`NN1` near zero, `NN2` `-0.04` to `-0.11` at `512/128`) than `constant_sum` and `row_l1_contraction` (`-0.12` to `-0.27`), while also confirming that random fixed feedback alignment (`B`) exhibits near-zero directional alignment with the exact equilibrium recurrent gradient `(I - J^T)^{-1} W_out^T e` in sparse cyclic graphs on daily financial features.

**Table 3.** Exact safe-Rust working-set byte footprint relative to Apple Silicon's `16 MiB` (`16,777,216` B) L2 cache per 6-core performance cluster (`u16` CSR at `6.0` B/sparse synapse; Almeida-Pineda adjoint scatter-add uses zero transpose CSR).

| Configuration | NN1 Forward CSR | NN1 Readout + Feedback | NN1 Buffers | NN2 Total | Combined Working Set | Share of `16 MiB` L2 | Adjoint Scratch (NN1) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary Regularized (`554h / 27,905e` + `140h / 4,160e`) | `145,278 B` | `35,456 B` | `44,602 B` | `33,152 B` | **`258,488 B` (`0.258 MB`)** | **`1.54%`** | `13,296 B` |
| Full Scale (`10,340h / 988,914e` + `1,065h / 66,457e`) | `5,519,892 B` | `661,760 B` | `445,828 B` | `459,659 B` | **`7,087,139 B` (`7.087 MB`)** | **`42.24%`** | `248,160 B` |

All `63` Rust runs plus Ridge-756 and 3-seed PyTorch `STATEFUL_HYSTERESIS_NET` completed in `80.5 s` total (`9` workers; primary runs `~3.1 s` each, `10k/1M` scale runs `~21.9 s` each).

## 3. Data Boundaries, 4-Timestamp Causality, and Multi-Cutoff Proof

Each morning uses strictly prior completed sessions across `16` disjoint buckets `[1,1,1,1,1,1,5,10,15,21,42,63,84,126,132,252] = 756` sessions (`757` price levels; verified by a Rust per-lag impulse unit test for all `756` lags across all 3 assets) yielding `1,824` input channels including explicit source-ID metadata (`src_btc`, `src_msci`, `src_tbill`) preserved in `mask_only` mode alongside availability fractions and observation ages.

The four explicit per-session clocks are `info_cutoff_ts < decision_ts (09:29 ET) < execution_ts (09:30 ET) < label_maturity_ts (16:00 ET or 13:00 ET half days)` on the NYSE/SPY session calendar without dropping Bitcoin weekend overnight returns (`(1 + r_overnight)(1 + r_intraday) == 1 + r_CC`). Bitcoin execution marks use the **5-minute bar-volume-weighted typical price proxy** `sum((H+L+C)/3 * vol_5m) / sum(vol_5m)` — explicitly **not** true tick or USD-turnover VWAP (`114,387` zero-volume bars, `0` duplicate timestamps, `0` outage gaps `> 300 s`, `0` incomplete 5-min UTC days, `1` hourly tail session on `2026-12-23`, `59` morning and `71` evening stale training fallbacks, `0` fallbacks in test). Pre-URTH MSCI World price index (`src_msci = 1`), the Jan 3–12 2012 SPY bridge (`src_msci = 2`), and dividend-adjusted `URTH` ETF (`src_msci = 3`) are explicitly distinguished, as are `BIL` (`src_tbill = 1`), `SHY` (`src_tbill = 2`), and uninvested `Cash` (`0%` return).

**Hard Causality & Accounting Verification:**
- Independent Python replay matched Rust daily `wealth`, `overnight`, `retention`, and `intraday` within `<= $1.40e-8` across all `63` runs.
- Step-2 prefix-invariance fee ledger test (`$100,000` zero-return path) verified `0.0` USD difference regardless of step-3 discrete vs fractional mix and zero fee / zero share mutation on `HOLD`.
- **Multi-cutoff raw-data truncation AND massive post-cutoff raw-data corruption** at **both** `2021-12-31` (`cut_2021`, `corrupt_2021`) and `2022-12-30` (`cut_2022`, `corrupt_2022`) produced **bit-for-bit identical** features, training `cycles`, pre-test model state SHA-256 hashes, decisions, share holdings, and wealth (`0.0` USD max prefix delta) up through each cutoff across all 3 seeds, while post-cutoff corrupted runs diverged massively (`$5,561` to `$5.38M`).

## 4. Replay

Run from the repository root with `POWSEC_DATA_ROOT` set to the local archive (`python3.14`, NumPy `2.5.5`, pandas `3.1.2`, PyTorch `2.16.0`). Keep raw panels outside the checkout.

```sh
work=$(mktemp -d)
r=research/round-20-coupled-rust
(cd programs/rust && cargo build --locked --release -p powsec-cli)
python3.14 -B "$r/prepare_data20.py" --out "$work"
python3.14 -B "$r/run20.py" --work "$work" --jobs 9
python3.14 -B "$r/controls20.py" --work "$work" --out "$work"
(cd "$r" && shasum -a 256 -c HASHES.txt)
```

For a self-contained synthetic run without vendor files, run `programs/rust/target/release/powsec-cli coupled-nn --config configuration/fixtures/coupled-nn-small.json --panel configuration/fixtures/coupled-nn.csv`.

## 5. Contents

Table 4 identifies every accompanying file.

**Table 4.** Directory contents. `Entry` links each file, and `Responsibility` states its purpose.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Changes to this directory |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Dated post-run audit clarifications to `PLAN.txt`, `run20.py`, and three-seed snapshots without altering sealed files |
| [PLAN.txt](PLAN.txt) | Wave-2 pre-specified design, nested validation contract, primary Holm family, and causality gates |
| [HASHES.txt](HASHES.txt) | SHA-256 checksums for the plan, programs, and reports |
| [prepare_data20.py](prepare_data20.py) | Local panel translation, source IDs, 5-min bar diagnostics, and multi-cutoff truncation/corruption proofs |
| [run20.py](run20.py) | Wave-2 Rust benchmark suite plus matched 756-day Ridge and `STATEFUL_HYSTERESIS_NET` comparators |
| [controls20.py](controls20.py) | Independent ledger replay, multi-cutoff verification, paired circular shifts, time-block bootstrap, random controls, and joint Holm correction |
| [results20.json](results20.json) | Main per-seed metrics, passive/Ridge/SHN baselines, normalization & online tri-comparisons, L2 footprint, Almeida-Pineda alignment, and provenance |
| [results20.txt](results20.txt) | Human-readable summary table across all runs and Holm tests |
| [ablation20.json](ablation20.json) | Complete per-seed metrics across all 21 Rust variants including cost stress (`0x–5x`) and lag (`0–5d`) |
| [controls20.json](controls20.json) | Paired circular shifts, `L=21`/`L=63` circular block bootstraps, random traders, annual attribution, and multi-cutoff checks |
| [topology20.json](topology20.json) | Training OOF & cycle topologies, state hashes, settling diagnostics, Almeida-Pineda stats, timings, and provenance digests |
