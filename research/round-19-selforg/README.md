---
title: "PoW Security Models Round 19 self-organizing and self-modifying networks for asset-class allocation"
document_type: "readme"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 19 self-organizing and self-modifying networks for asset-class allocation

This directory tests whether neural networks that change their own structure allocate better between Bitcoin, world shares (MSCI World), and short-term US Treasury bills than the same networks with that ability switched off. It covers seven planned architectures and one companion, with settings locked on 2016–2019 data and scored from `2020-01-02` to `2026-12-23` on nine seeds.

## 1. Result

**No. None of the seven architectures passes the planned gate, and none does measurably better than its static twin.** The result is 0 of 7 in the planned first run and still 0 of 7 after the code defects in section 7 were repaired.

- **The network chosen before 2020 failed.** `KOHONEN_KSOM_REGIME`, the self-organizing map, had the best validation score. It ended at $645,962 against $679,308 for holding Bitcoin, with a smaller maximum drawdown (−42.5% against −76.6%).
- **Structural change added nothing measurable.** The difference between each network and its static twin ranges from −0.022 to +0.035 in annual log growth, and every 95% interval includes zero.
- **A plain linear policy did as well.** A ridge regression on the same features ended at $1,233,567 with the highest Sharpe ratio in the table (1.28) and a −34.5% maximum drawdown.
- **Four networks did well on Bitcoin alone.** After the repairs, `FASTWEIGHT`, `SELFSURGERY`, `MORPHACT`, and `MODULAR_SPLIT` meet the wealth, timing, and random-trader conditions. They fail on transfer: none works on either crypto panel. Their static twins are not measurably worse, so this is not evidence for self-organization.

The gate has four conditions: more wealth than Bitcoin and equal thirds, Holm-adjusted timing, Holm-adjusted random traders, and success on at least two of three external markets. The verdict is the same whether Bitcoin is measured at zero delay, as registered, or over the same zero to five delays.

## 2. Holdout results

Table 1 lists the first run as registered. Entries marked post-hoc come from the correction run. Start capital is $100,000 and fees per side are 0.20% (Bitcoin), 0.05% (MSCI World), and 0.02% (Treasury bills).

**Table 1.** Holdout from `2020-01-02` to `2026-12-23` (1,753 sessions). `0–5d mean` averages the final value over zero to five sessions of execution delay. `Shift p` compares the strategy with 1,712 circular shifts of its own weights, and `Holm` adjusts it across the seven primaries. `Chimp p (turnover)` uses 10,000 random traders matched on trade count and annual turnover (post-hoc).

| Strategy | Final | 0–5d mean | Sharpe | Max drawdown | Turnover per year | Shift p | Holm | Chimp p (registered) | Chimp p (turnover) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Always Bitcoin | $679,308 | $618,046 | 0.72 | −76.6% | 0.0 | — | — | — | — |
| Always MSCI World | $222,175 | $222,708 | 0.55 | −34.0% | 0.0 | — | — | — | — |
| Always US Treasury bills | $121,072 | $121,072 | — | −0.2% | 0.0 | — | — | — | — |
| Equal thirds, every month start (post-hoc fix) | $353,966 | $345,884 | 0.80 | −39.4% | 0.4 | — | — | — | — |
| Static ridge policy (linear, same 28 features) | $1,233,567 | $1,021,837 | 1.28 | −34.5% | 6.1 | 0.0228 | — | 0.0001 | 0.0001 |
| `KOHONEN_KSOM_REGIME` (selected before 2020) | $645,962 | $632,281 | 1.01 | −42.5% | 2.0 | 0.0228 | 0.0683 | 0.0010 | 0.0001 |
| `GROWING_NEURAL_GAS_POLICY` | $617,278 | $582,033 | 0.99 | −43.5% | 1.6 | 0.0269 | 0.0683 | 0.0006 | 0.0001 |
| `FASTWEIGHT_OJA_HOMEOSTATIC` | $1,259,089 | $1,111,124 | 1.05 | −49.5% | 3.5 | 0.0006 | 0.0041 | 0.0001 | 0.0001 |
| `SELFSURGERY_GROW_PRUNE` | $1,210,258 | $1,033,478 | 1.04 | −53.9% | 13.5 | 0.0117 | 0.0555 | 0.0001 | 0.0001 |
| `MORPHACT_BASIS_POLICY` (first run, never rewired) | $1,245,412 | $1,036,567 | 1.04 | −54.2% | 12.6 | 0.0111 | 0.0555 | 0.0001 | — |
| `MORPHACT_BASIS_POLICY` (repaired, post-hoc) | $1,287,555 | $1,055,803 | 1.06 | −53.6% | 12.3 | 0.0029 | 0.0146 | — | 0.0001 |
| `MODULAR_SPLIT_ROUTER` | $1,002,986 | $862,498 | 0.99 | −53.1% | 10.8 | 0.0023 | 0.0140 | 0.0001 | 0.0001 |
| `NEAT_RECURRENT_POLICY` | $232,183 | $199,043 | 0.48 | −48.8% | 9.9 | 0.8576 | 0.8576 | 0.0064 | 0.9907 |
| `PLASTIC_REWIRING_TDNN` (companion) | $1,080,026 | $1,078,289 | 0.97 | −56.0% | 25.5 | 0.0181 | — | 0.0001 | 0.0001 |

Three points matter when reading Table 1:

- **Validation did not find the holdout leaders.** The four primaries that beat Bitcoin after 2020 all had negative validation scores. The two that scored best before 2020 (`KOHONEN_KSOM_REGIME` at +0.211 and `GROWING_NEURAL_GAS_POLICY` at +0.200) trail Bitcoin's lag-0 result. Holding Bitcoin scored +0.282 in the same validation, above every network.
- **2022 carries the lead over Bitcoin.** Without 2022, all seven primaries and the static ridge policy fall behind Always Bitcoin. Only the companion stays ahead.
- **The random-trader test is weak.** These traders average one third in Bitcoin, while the leading networks hold about 60%. The test therefore rewards Bitcoin exposure as well as timing.

## 3. Does self-organization itself help?

**No measurable effect.** Table 2 compares each network with its static twin. Every interval includes zero.

**Table 2.** Self-organizing minus static, as the difference in annual log growth averaged over six execution delays. Intervals come from a paired block bootstrap (21-session blocks, 10,000 draws). `Seed wins` counts seeds with a higher 0–5d mean than the static twin.

| Architecture | Static twin | Static 0–5d mean | Difference per year | 95% interval | p | Holm | Seed wins of 9 |
|---|---|---:|---:|---|---:|---:|---:|
| `KOHONEN_KSOM_REGIME` | Frozen initial prototypes | $612,463 | +0.005 | −0.008 to +0.019 | 0.491 | 1.000 | 7 |
| `GROWING_NEURAL_GAS_POLICY` | Frozen ring of 24 prototypes | $517,668 | +0.017 | −0.002 to +0.039 | 0.100 | 0.701 | 7 |
| `FASTWEIGHT_OJA_HOMEOSTATIC` | Fast learning rate zero | $1,173,342 | −0.008 | −0.037 to +0.020 | 0.589 | 1.000 | 4 |
| `SELFSURGERY_GROW_PRUNE` | No splitting or pruning | $1,050,916 | −0.002 | −0.021 to +0.018 | 0.837 | 1.000 | 5 |
| `MORPHACT_BASIS_POLICY` (repaired) | Fixed ReLU, same fixed mask | $824,806 | +0.035 | −0.018 to +0.099 | 0.238 | 1.000 | — |
| `MODULAR_SPLIT_ROUTER` | Three modules, uniform routing | $1,001,414 | −0.022 | −0.074 to +0.027 | 0.395 | 1.000 | 1 |
| `NEAT_RECURRENT_POLICY` | No hidden nodes, one tick | $177,866 | +0.016 | −0.054 to +0.084 | 0.655 | 1.000 | 6 |
| `PLASTIC_REWIRING_TDNN` (companion) | Fixed mask | $1,054,292 | +0.003 | −0.002 to +0.010 | 0.279 | — | 7 |

- **Static twins show the same timing signal.** Static `FASTWEIGHT` (shift p 0.0047), `SELFSURGERY` (0.0023), and `MODULAR_SPLIT` (0.0076) also have low unadjusted shift p-values. Whatever timing these networks have does not come from changing their structure.
- **`MORPHACT` has the largest estimate, and it comes from the activation functions.** Learnable activations add +0.031 per year over fixed ReLU (interval −0.022 to +0.097). Rewiring adds +0.004 (−0.001 to +0.010).
- **`MODULAR_SPLIT` does no better against a five-module control** (−0.020, interval −0.072 to +0.029), so its smaller registered control does not explain the result.
- **The networks do not beat a linear policy.** Against the static ridge policy on the same features, the six architectures other than `NEAT` differ by −0.080 to +0.012 per year, with every interval including zero. `NEAT` is worse (−0.235, Holm p 0.033). The ridge policy had a negative validation score, so it would not have been selected before 2020 either.
- **Beating their own average allocation is not established.** Against a monthly rebalanced mix with the same mean weights, `KOHONEN` (+0.071) and `FASTWEIGHT` (+0.114) reach p = 0.048 unadjusted. No positive result survives Holm adjustment (0.288).

An interval that includes zero does not prove the effect is zero. With one seven-year path, effects smaller than a few percent per year cannot be resolved.

## 4. Other factors

These comparisons are single-path point estimates from [ablation19.json](ablation19.json), without intervals.

**Table 3.** 0–5d mean final value, in thousands of dollars, when one factor changes. `Base` uses normalized activations, the relative-utility target, 21 sessions, mixed features, and frozen weights. `n/a` marks settings the companion's code does not implement.

| Architecture | Base | No normalization | Crash target | 5 days | 63 days | Close-only features | 5-minute features | Online 0.05 | Online 0.15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `KOHONEN_KSOM_REGIME` | 632 | 523 | 597 | 473 | 819 | 630 | 643 | 619 | 538 |
| `GROWING_NEURAL_GAS_POLICY` | 582 | 549 | 630 | 459 | 781 | 594 | 593 | 570 | 511 |
| `FASTWEIGHT_OJA_HOMEOSTATIC` | 1,111 | 1,059 | 714 | 1,109 | 1,034 | 1,204 | 1,148 | 969 | 761 |
| `SELFSURGERY_GROW_PRUNE` | 1,033 | 1,133 | 851 | 988 | 942 | 980 | 1,156 | 496 | 444 |
| `MORPHACT_BASIS_POLICY` (first run) | 1,037 | 1,046 | 801 | 968 | 912 | 1,044 | 1,108 | 636 | 490 |
| `MODULAR_SPLIT_ROUTER` | 862 | 879 | 508 | 763 | 841 | 824 | 930 | 859 | 844 |
| `NEAT_RECURRENT_POLICY` | 199 | 173 | 136 | 217 | 224 | 235 | 224 | 202 | 210 |
| `PLASTIC_REWIRING_TDNN` (companion) | 1,078 | 1,083 | 1,099 | 976 | 1,099 | n/a | n/a | n/a | n/a |

- **Online adaptation lowers final value in six of seven primaries.** It roughly halves `SELFSURGERY` and cuts `MORPHACT` by 39% at the weaker rate. `NEAT` gains slightly from a very low base.
- **The relative-utility target beats Round 15's crash target in six of seven primaries.** The exception is `GROWING_NEURAL_GAS_POLICY`.
- **Normalization is mixed.** It raises final value in four of seven primaries. In 2021–2022 it deepens the `FASTWEIGHT` drawdown from −34.7% to −49.5%.
- **The best horizon depends on the architecture.** The two prototype maps and `NEAT` do best at 63 sessions, and the other four at 21.
- **Five-minute features show no consistent gain** over daily-close features (four of seven primaries higher).

## 5. Cross-market transfer

Table 4 uses the repaired training pools. A panel passes if the strategy has either a smaller average drawdown or higher growth than a constant share of the same average size.

**Table 4.** Transfer to six major coins, 483 Binance coins (171 of them delisted), and 54 equity series. `Fall` is the average maximum drawdown of the strategy, then of the constant share. `Growth` is the cumulative log growth above the constant share. The last two columns count passing panels before and after the repair.

| Architecture | Six coins: fall | Growth | 483 coins: fall | Growth | 54 equities: fall | Growth | Passes, first run | Passes, repaired |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `KOHONEN_KSOM_REGIME` | −62.8% / −43.0% | −1.26 | −80.2% / −70.3% | −0.49 | −25.0% / −18.2% | +0.14 | 1 | 1 |
| `GROWING_NEURAL_GAS_POLICY` | −64.7% / −44.2% | −1.27 | −81.0% / −70.9% | −0.51 | −25.1% / −18.4% | +0.13 | 1 | 1 |
| `FASTWEIGHT_OJA_HOMEOSTATIC` | −73.0% / −52.9% | −1.53 | −85.3% / −77.3% | −0.57 | −26.9% / −20.0% | +0.03 | 0 | 1 |
| `SELFSURGERY_GROW_PRUNE` | −75.6% / −52.0% | −1.69 | −85.4% / −76.7% | −0.54 | −23.6% / −20.7% | +0.08 | 0 | 1 |
| `MORPHACT_BASIS_POLICY` | −76.1% / −55.2% | −1.67 | −87.1% / −79.2% | −0.58 | −27.5% / −21.7% | +0.15 | 0 | 1 |
| `MODULAR_SPLIT_ROUTER` | −67.2% / −52.2% | −1.46 | −86.0% / −79.1% | −0.50 | −25.1% / −20.6% | +0.10 | 0 | 1 |
| `NEAT_RECURRENT_POLICY` | −67.4% / −38.7% | −1.35 | −77.5% / −61.8% | −0.54 | −11.5% / −11.9% | +0.15 | 0 | 1 |
| `PLASTIC_REWIRING_TDNN` (companion) | −75.9% / −54.5% | −1.98 | −90.5% / −79.8% | −0.96 | −23.8% / −22.6% | +0.01 | 0 | 1 |

- **Both crypto panels fail for every network, in both runs.** Drawdowns are deeper and growth is lower than for a constant share.
- **The equity panel passes for every network after the repair, mostly through growth alone.** Only `NEAT` also has a smaller drawdown. The best unadjusted growth p-value is 0.021 (`NEAT`), which does not survive adjustment for seven tests.
- **The repair made crypto transfer worse.** The repaired pools use only the latest 504 sessions per series, so this comparison mixes a wider choice of coins with a shorter history. It does not isolate the pooling defect.

## 6. Controls

- **Replay:** the sealed code reproduces the validation scores from all 96 runs, and the 0–5d ensemble means from all 144 self-organizing and static holdout runs, with a difference of exactly 0.0. The rewritten transfer scorer also matches the first run exactly on the three architectures tested.
- **No look-ahead found:** cutting all raw inputs at `2022-12-30` and retraining leaves all 755 earlier decisions unchanged (maximum weight difference 0.0) for the eight frozen networks, the seven primaries at online rate 0.05, and the repaired `MORPHACT`.
- **Shuffled training:** no primary reaches Holm significance when trained on permuted outcomes. `MODULAR_SPLIT_ROUTER` still shows an unadjusted p of 0.0187 and ends at $638,461, so its first-run timing result deserves extra caution.
- **Fee ledger:** the prefix test gives exactly 0.0 difference, with $99,550.60 after step 2 on both paths.
- **Fees:** at five times the fees, `FASTWEIGHT` still ends at $1,007k, while `SELFSURGERY` ($540k), `MORPHACT` ($583k), and `MODULAR_SPLIT` ($497k) fall below Always Bitcoin ($674k).
- **Five-minute bars:** 1,575,360 bars with no duplicates or gaps. 114,387 bars and three whole days have zero volume.

[topology19.json](topology19.json) shows what the networks did with their structure:

- The growing gas always filled its 24-node limit.
- The Oja memory sat at its norm cap throughout (mean spectral norm 2.49 of 2.5).
- `SELFSURGERY` always made six splits and removed no isolated unit.
- `NEAT` evolved fewer than one recurrent edge per network on average.
- Dead map units still formed in the first run (2.8 of 36 in the 2020 refit), because the conscience term was too small to act. Scaling it to the data cut the average from 0.76 to 0.05 but did not improve returns (−0.006 per year, interval −0.014 to +0.001).
- Regime cluster purity fell from 0.62 to 0.55. It is measured on training data, not on unseen data.

## 7. Defects and limits

The first run contained code defects, found by checking its telemetry against its code. The sealed first-run files are unchanged, and [AMENDMENTS.txt](AMENDMENTS.txt) lists every defect. The main ones are:

- **`MORPHACT` never rewired an edge**, and its control had about half its parameters.
- **The cross-market training pools were not pools.** The 2026 "six-coin" pool contained only XLM, and the equity pool used 6 of 25 series.
- **The equal-thirds benchmark** rebalanced at 51 of 83 month starts.
- **The companion's online and feature variants** were never implemented, so its unchanged numbers there mean nothing.

These limits apply to every number here:

- **The correction run is post-hoc.** The holdout had been seen before it was designed, so its p-values do not come from tests planned before the run.
- **Bitcoin's 2020–2026 path was known** from earlier rounds. This is a historical test, not a live forecast.
- **The plan was not committed before the first run.** The program checks the plan hash before running and records it in the results, but this gives no independent time stamp. The code was also last edited after validation ran. The exact replay shows this did not affect validation, but whether the holdout was seen before that edit is unknown.
- A second program later checked this round from the sealed files. It does not show when choices were made. See the [second program and its findings](../checks/round-19-second-program/README.md).

## 8. Run it again

```sh
export POWSEC_DATA_ROOT=/path/to/cached/research-inputs
python3.14 val19.py --workers 12
python3.14 test19.py --workers 12
python3.14 ablation19.py --workers 14
python3.14 controls19.py --workers 14
python3.14 correction19.py --workers 14
```

Every program also accepts `--data-root` and runs without data using `--check`. To verify the files, run `shasum -a 256 -c HASHES.txt`.

## 9. Contents

Table 5 maps each entry of this directory to its responsibility.

**Table 5.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, sealed as line 1 of `HASHES.txt` |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Defects found after the first run, reading limits, and the sealed correction design |
| [HASHES.txt](HASHES.txt) | SHA-256 digests of the plan, programs, and results |
| [data19.py](data19.py) | Causal data loader, fee ledger, cross-market panels, and statistical tests |
| [selforg19.py](selforg19.py) | Eight network architectures, their static twins, benchmarks, and the walk-forward engine |
| [val19.py](val19.py) | Validation on 2016–2019 and the settings lock |
| [test19.py](test19.py) | First-run holdout, cross-market transfer, and primary gate |
| [ablation19.py](ablation19.py) | Four factorial comparisons, including the static twins |
| [controls19.py](controls19.py) | Truncation, shuffled-training, permutation, fee, delay, and start-date controls |
| [correction19.py](correction19.py) | Post-hoc replay and repairs, paired bootstrap, and recomputed gate |
| [val19.json](val19.json) | Validation scores and locked settings |
| [test19.json](test19.json) | First-run holdout results and registered verdict |
| [test19.txt](test19.txt) | First-run comparison table as text |
| [ablation19.json](ablation19.json) | First-run factorial results |
| [controls19.json](controls19.json) | First-run control results |
| [topology19.json](topology19.json) | Structure telemetry for each architecture and refit year |
| [correction19.json](correction19.json) | Correction results, paired intervals, and recomputed gate |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
