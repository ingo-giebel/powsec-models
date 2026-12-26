---
title: "PoW Security Models Round 17 Buy/Sell/Hold decision rules and neural policy representations"
document_type: "readme"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-26"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 17 Buy/Sell/Hold decision rules and neural policy representations

This directory holds the Round 17 (`M5` extension) systematic study of Buy/Sell/Hold portfolio decision mechanisms and end-to-end neural-network policy representations across Bitcoin (`BTC`), world shares (`MSCI` World), and US Treasury bills (`TBILL`), plus cross-market generalization checks across 98 global markets (`2014–2026`) and 483 survivorship-free crypto pairs (`2019–2026`, including `171` delisted histories).

All hyperparameters were tuned strictly on pre-2020 validation data (`2014–2019` for rhythm-free models, `2016–2019` with year-causal class values for forecast-dependent rules) and sealed in [val17.json](val17.json) before evaluating the `2020-01-02` to `2026-12-23` holdout. Every stochastic and neural model was evaluated across `9` deterministic seeds (`0..8`), scored on `0..5` trading days of extra execution delay, tested against `1,712` circular shifts (`>= 21` sessions) and `10,000` random chimpanzees with Holm-Bonferroni correction, and audited for zero look-ahead via `2022-12-30` full-pipeline truncation.

## 1. Result

**Neither pre-registered primary beat threshold passed, yet the experiments isolate clear mechanistic gains from stateful hysteresis, direct cost-aware policy gradients, and cross-market risk control—while confirming that extreme Bitcoin gains do not transfer out-of-market.**

- **Part 1 — Decision-layer improvements vs. `Joint OR-Alarm` (`$4,543k`, `0–5d` mean `$3,282k`, `−36.4%` max DD):** None of the four pre-registered rule modifications (`HYSTERESIS_DEADBAND_JOINT`, `FRACTIONAL_KELLY_CONVICTION`, `DRAWDOWN_COOLING_HYBRID`, `REGIME_FILTERED_TREND_STRESS`) beat `Joint OR-Alarm` on `0–5d` execution-delay mean wealth (`0/4` passed `passes_beat_joint_rule`, Holm-adjusted paired shift `p = 1.0`). However, each exposed a concrete structural trade-off:
  - **`HYSTERESIS_DEADBAND_JOINT`** (`$2,781k`, `0–5d` mean `$2,768k`, `−43.7%` DD, `15` trades vs. Joint's `39`) cut turnover by `61%` (`5.6 -> 2.2x/yr`) and **eliminated execution-lag fragility** (`−0.5%` decay across `0..5d` vs. Joint's `−27.8%` decay; at lag `5` it outperformed Joint `$2,815k` vs. `$2,269k`), while retaining `$2,373k` at `5x` trading fees (`−14.7%` erosion vs. Joint's `−33.0%`).
  - **`FRACTIONAL_KELLY_CONVICTION`** (`$567k`, `0–5d` mean `$571k`, Sharpe `1.16`, Calmar `1.33`) compressed maximum drawdown to **`−21.3%`** (`p_fall = 0.0269`, vs. `−76.6%` BTC and `−36.4%` Joint) with zero lag decay (`+0.7%`), but its pre-2020-locked `k_frac = 0.25` held only `20%` average BTC exposure and lagged buy-and-hold on terminal wealth.
  - **`DRAWDOWN_COOLING_HYBRID`** (`$2,779k`, `0–5d` mean `$2,534k`, `−36.4%` DD, Sharpe `1.40`) preserved Joint's exact drawdown floor (`p_itself = 0.0187`, Holm `0.075`; `p_chimp = 0.0018`) while giving up rebound compounding during its 15-day staged re-entry ladder.
  - **Rhythm-free comparison (`REGIME_FILTERED_TREND_STRESS` vs. companion `DRAWDOWN_COOLING_RF`):** Pure price/volatility/stress-z rule `REGIME_FILTERED_TREND_STRESS` cut max drawdown from `−76.6%` to `−41.3%` (`p_fall = 0.0374`) with positive lag drift (`$498k -> $528k` `0–5d` mean), but trailed Always Bitcoin (`$679k`). By contrast, the secondary rhythm-free companion `DRAWDOWN_COOLING_RF` (coupling `Market Stress & Credit` with a trend gate and cooling ladder, zero halving/rhythm input) reached **`$3,369k`** (`0–5d` mean `$2,665k`, Sharpe `1.48`, Calmar `1.81`, max DD `−36.4%`, `p_itself = 0.0088`, `p_chimp = 0.0004`)—showing how strongly Bitcoin's 2020–2026 gains depend on macro-credit stress timing rather than price-only rules, a result that did **not** transfer to the 98 global markets or 483 coins.
- **Part 2 — Five End-to-End Rhythm-Free Neural Policy Architectures (zero halving/rhythm inputs, 9-seed ensembles):** Four of five direct policy architectures beat `Always Bitcoin` (`$679k`) on both lag-0 and `0–5d` delay-mean wealth and beat `99.99%` of trade-matched discrete chimpanzees (`p_chimp = 0.0001`), though **none achieved Holm-adjusted circular-shift `p_itself < 0.05` on Bitcoin alone** (`0/5` passed `passes_btc_standalone`):
  1. **`STATEFUL_HYSTERESIS_NET` led Part 2:** **`$1,393k`** (`+1.04` doublings vs. BTC, `0–5d` mean **`$1,262k`**, Sharpe `1.07`, Calmar `0.82`, max DD `−55.8%`, `9/9` seeds beating BTC on both lag-0 and `0–5d` mean, `60/60` monthly start dates beating BTC, `+12.0%` vs. BTC even excluding 2022, and `$1,027k` still surviving `5x` fees). Compared directly against stateless `DIFF_WEALTH_POLICY` on identical features and loss, adding explicit previous-weight state `w_{t-1}` and a learned hold gate `g_t` (converged to mean `g_stay = 0.68` and mean BTC hysteresis gap `+0.70`) cut turnover by **`62%`** (`12.4 -> 4.7x/yr`), boosted `0–5d` mean wealth by **`+53.4%`** (`$822k -> $1,262k`), and improved max drawdown by **`15.8` percentage points** (`−71.6% -> −55.8%`).
  2. **`NEAT_TINY_POLICY`** (`<= 20` connections, mean `13.8` edges across 9 pre-2020 seeds; `6/9` seeds independently evolved state-hysteresis edges from `prev_risky_weight`): **`$1,175k`** (`0–5d` mean `$980k`, Sharpe `1.05`, max DD `−51.9%`, `7/9` seeds beating BTC, strongest raw circular shift in Part 2 at `p_itself = 0.0350`, Holm `0.175`).
  3. **`DIFF_WEALTH_POLICY`** (stateless differentiable log-wealth MLP): `$1,004k` (`0–5d` mean `$822k`, `9/9` seeds beating BTC, `p_itself = 0.1097`, Holm `0.327`), vulnerable to high turnover (`12.4x/yr`, eroding to `$453k` under `5x` fees).
  4. **`TDNN_DIRECT_POLICY`** (63-day dilated causal Conv1d): `$790k` at lag 0, rising to **`$883k`** mean across `0–5d` lag (`+11.8%` anti-fragility under delay; `6/9` seeds beating BTC; `p_itself = 0.1092`), because `90.0%` of its input saliency comes from medium-horizon lags `5..62` sessions rather than single-day price ticks.
  5. **`COST_AWARE_Q_POLICY`** (Discrete Distributional Quantile FQI): **collapsed to `99%` US T-bills** (`$116k`, `−16.5%` DD, `3` trades, `0/9` seeds beating BTC, `p_itself = 0.678`). Under pre-2020-locked tail risk aversion (`kappa = 1.0`), Bellman bootstrapping over noisy daily returns drove risk-adjusted Q-values for volatile assets below cash, even though the network learned a real switching-cost hysteresis margin (`+0.00695`).
  - **Controlled signal-fed policy-head ablation:** Feeding the exact causal Joint/Stress/Rhythm summary signals (`X_sig`) to `STATEFUL_HYSTERESIS_SIGNALS` yielded `$1,972k` (`0–5d` mean `$1,900k`, only `−3.6%` lag decay), **`−33.7%` max DD** (`p_fall = 0.0006`—tighter than `Joint OR-Alarm`'s `−36.4%`!), and `3.1x/yr` turnover (`9/9` seeds beating BTC). Softmax diversification delivered superior lag stability and drawdown control at the cost of lower upside compounding than binary all-in switching.
- **Cross-Market & Survivorship-Free Transfer (98 Global Markets + 483 Crypto Pairs including 171 Delisted):**
  - **98 Global Markets (`2014–2026`, `0.05%` cost, native exchange trading days):** Only **three** strategies achieved smaller mean maximum drawdown than their matched constant-share benchmark: **`DIFF_WEALTH_POLICY_UNIV`** (`−17.4%` vs. `−20.0%` constant, `69%` of markets smaller DD, `p_fall = 0.0239`), **`STATEFUL_HYSTERESIS_NET_UNIV`** (`−16.0%` vs. `−18.5%` constant, `68%` of markets smaller DD, `p_fall = 0.0239`), and **`Adaptive Volatility Targeting`** (`−39.9%` vs. `−43.4%` constant, `66%` of markets, `p_fall = 0.0391`). Every binary trend or drawdown-cooling rule had deeper mean drawdown than its matched constant share (`6%–37%` smaller DD). However, **no strategy beat matched constant share on both drawdown and cumulative log growth** (`DIFF_WEALTH_UNIV` `+0.448` vs. `+0.537` constant; `STATEFUL_HYSTERESIS_UNIV` `+0.441` vs. `+0.515` constant).
  - **483 Survivorship-Free Crypto Pairs (`2019–2026`, `0.20%` cost; `312` surviving + `171` delisted; buy-and-hold mean log growth `−2.055`, delisted `−2.214`):** `FRACTIONAL_KELLY_RF` delivered positive mean log growth (`+0.266` vs. `+0.150` constant and `−2.055` held, `p_growth = 0.0036`, `+0.272` on the `171` delisted coins) at deeper DD than its `12%` constant share (`−41.1%` vs. `−20.4%`); `Adaptive Volatility Targeting` beat constant share on both DD (`−92.5%` vs. `−93.7%`, `p_fall = 0.0036`) and log growth (`−1.465` vs. `−1.654`, `p_growth = 0.0036`). Zero-retraining universal neural policies trained strictly on the 98 non-crypto markets (`DIFF_WEALTH_POLICY_UNIV` `−0.092` vs. `−0.090` constant; `STATEFUL_HYSTERESIS_NET_UNIV` `−0.116` vs. `−0.099` constant) preserved `~2.0` log-growth units relative to holding failed coins without the severe drawdown blow-ups of binary trend rules (`MA200` `−73.6%` vs. `−38.7%` constant; `DRAWDOWN_COOLING_RF` `−29.6%` vs. `−6.7%` constant, `p_fall = 0.9643`).

## 2. Bitcoin Holdout Summary (`2020-01-02` to `2026-12-23`, `$100,000` Start)

**Table 1.** All nine existing benchmarks, four Part-1 rule improvements (plus two rhythm-free companions), five Part-2 rhythm-free neural policy networks, and two signal-fed policy-head ablations. Values in thousands of USD (`End $k` at next-close execution, `0–5d $k` arithmetic mean across 0–5 trading days extra delay). `HlmS` is the Holm-Bonferroni adjusted circular-shift `p_itself` within each pre-registered family (`A`: 4 rules, `B`: 5 neural policies).

| Strategy | Group | End ($k) | 0–5d Mean ($k) | Ann LogG | Sharpe | Calmar | Max DD | Trades | Turn (/yr) | Dbl vs BTC | p_itself | p_chimp | p_fall | Score | Holm p_itself |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Always Bitcoin | Bench | 679.3 | 679.3 | 0.275 | 0.72 | 0.41 | −76.6% | 0 | 0.0 | +0.00 | 1.0000 | 0.2425 | 1.0000 | +0.000 | — |
| Constant Rebalanced 50/50 | Bench | 514.8 | 514.8 | 0.236 | 0.78 | 0.49 | −54.3% | 83 | 0.4 | −0.40 | 0.5096 | 0.1524 | 0.0660 | −0.000 | — |
| 200-Day Moving Average | Bench | 564.8 | 846.5 | 0.249 | 0.72 | 0.40 | −70.7% | 76 | 10.9 | −0.27 | 0.3771 | 0.1302 | 0.4647 | +0.023 | — |
| Stop-Loss 1.5x Swing | Bench | 870.1 | 493.4 | 0.311 | 0.83 | 0.56 | −65.7% | 40 | 5.8 | +0.36 | 0.1588 | 0.0703 | 0.1635 | −0.035 | — |
| Adaptive Volatility Targeting | Bench | 650.5 | 654.6 | 0.269 | 0.72 | 0.42 | −73.8% | 55 | 0.6 | −0.06 | 0.6252 | 0.1155 | 0.4396 | −0.002 | — |
| Learned Rhythm | Bench | 2,717.5 | 2,767.2 | 0.475 | 1.17 | 1.15 | −53.1% | 3 | 0.4 | +2.00 | 0.0356 | 0.0045 | 0.2364 | +0.171 | — |
| Market Stress & Credit | Bench | 2,581.9 | 1,609.6 | 0.467 | 1.17 | 1.12 | −53.2% | 59 | 8.5 | +1.93 | 0.0018 | 0.0028 | 0.0047 | +0.131 | — |
| Leading Rhythm+Bubble | Bench | 3,251.8 | 3,183.6 | 0.501 | 1.19 | 1.22 | −53.1% | 3 | 0.4 | +2.26 | 0.0152 | 0.0021 | 0.1512 | +0.167 | — |
| Joint OR-Alarm Model | Bench | 4,543.0 | 3,281.6 | 0.549 | 1.43 | 2.01 | −36.4% | 39 | 5.6 | +2.74 | 0.0058 | 0.0003 | 0.0035 | +0.195 | — |
| `HYSTERESIS_DEADBAND_JOINT` | Rule (A) | 2,781.2 | 2,767.7 | 0.478 | 1.26 | 1.40 | −43.7% | 15 | 2.2 | +2.03 | 0.0327 | 0.0036 | 0.0076 | +0.192 | 0.098 |
| `FRACTIONAL_KELLY_CONVICTION` | Rule (A) | 567.3 | 571.1 | 0.250 | 1.16 | 1.33 | −21.3% | 177 | 3.7 | −0.26 | 0.1243 | 0.0747 | 0.0269 | +0.107 | 0.249 |
| `DRAWDOWN_COOLING_HYBRID` | Rule (A) | 2,779.1 | 2,534.1 | 0.478 | 1.40 | 1.68 | −36.4% | 48 | 5.3 | +2.03 | 0.0187 | 0.0018 | 0.0210 | +0.188 | 0.075 |
| `REGIME_FILTERED_TREND_STRESS` | Rule (A) | 497.9 | 528.1 | 0.231 | 0.75 | 0.63 | −41.3% | 174 | 10.3 | −0.45 | 0.2364 | 0.1083 | 0.0374 | −0.058 | 0.249 |
| `FRACTIONAL_KELLY_RF` | RuleRF | 782.0 | 710.8 | 0.296 | 1.03 | 1.13 | −30.5% | 299 | 9.0 | +0.20 | 0.0601 | 0.0139 | 0.0257 | +0.050 | — |
| `DRAWDOWN_COOLING_RF` | RuleRF | 3,369.1 | 2,665.3 | 0.506 | 1.48 | 1.81 | −36.4% | 74 | 8.9 | +2.31 | 0.0088 | 0.0004 | 0.0193 | +0.170 | — |
| `DIFF_WEALTH_POLICY` | Neural (B) | 1,004.3 | 822.2 | 0.332 | 0.94 | 0.55 | −71.6% | 1,459 | 12.4 | +0.56 | 0.1097 | 0.0001 | 0.6737 | +0.038 | 0.327 |
| `STATEFUL_HYSTERESIS_NET` | Neural (B) | 1,392.9 | 1,261.5 | 0.379 | 1.07 | 0.82 | −55.8% | 1,641 | 4.7 | +1.04 | 0.0584 | 0.0001 | 0.1705 | +0.102 | 0.234 |
| `TDNN_DIRECT_POLICY` | Neural (B) | 790.3 | 883.3 | 0.297 | 0.83 | 0.50 | −69.9% | 1,323 | 11.9 | +0.22 | 0.1092 | 0.0001 | 0.5260 | +0.061 | 0.327 |
| `COST_AWARE_Q_POLICY` | Neural (B) | 116.0 | 125.6 | 0.021 | −0.11 | 0.13 | −16.5% | 3 | 0.4 | −2.55 | 0.6778 | 0.8279 | 0.9276 | +0.001 | 0.678 |
| `NEAT_TINY_POLICY` | Neural (B) | 1,175.1 | 979.6 | 0.354 | 1.05 | 0.82 | −51.9% | 1,747 | 9.8 | +0.79 | 0.0350 | 0.0001 | 0.1354 | +0.045 | 0.175 |
| `DIFF_WEALTH_POLICY_SIGNALS` | NeuSig | 1,851.1 | 1,993.3 | 0.420 | 1.23 | 1.40 | −37.1% | 1,673 | 7.6 | +1.45 | 0.0572 | 0.0001 | 0.0099 | +0.134 | — |
| `STATEFUL_HYSTERESIS_SIGNALS` | NeuSig | 1,971.8 | 1,899.9 | 0.429 | 1.27 | 1.59 | −33.7% | 1,712 | 3.1 | +1.54 | 0.0461 | 0.0001 | 0.0006 | +0.126 | — |

## 3. What the Neural Policies Actually Learned

Policy introspection in [info17-policies.json](info17-policies.json) confirms that end-to-end cost-aware objectives induce interpretable financial structure directly from data:

- **Learned Neural Hysteresis (`STATEFUL_HYSTERESIS_NET`):** Across the `21 x 21` `(trend_z, macro_stress_z)` probe grid, conditioning on currently holding BTC (`w_{t-1} = [1, 0, 0]`) versus US T-bills (`[0, 0, 1]`) produced a mean BTC-weight hysteresis gap of **`+0.6968`** (maximum `+0.9271`) with a learned daily hold gate `g_stay` averaging `0.681–0.685`.
- **Human-Readable Neuroevolved Policy (`NEAT_TINY_POLICY`, `<= 20` connections):** Across all 9 pre-2020 seeds (`2020-01-01` refit), genomes averaged `13.8` edges (maximum `20`), and `6/9` seeds independently evolved a self-hysteresis edge from `prev_risky_weight`. Representative Seed 0 (`18` edges, trained strictly `<= 2019-12-31`) evolved:
  - `logit_BTC = +0.039 + 0.877*dist_1y_high + 2.780*prev_risky_weight`
  - `logit_TBILL = -0.280 - 0.570*ret_6m + 3.067*ret_2y + 1.067*vol_3m_vs_2y + 0.841*days_since_1y_high - 2.190*msci_mom63 + 0.894*rates_dollar`
- **Medium-Horizon Temporal Filter (`TDNN_DIRECT_POLICY`):** Gradient saliency across its `63`-session causal window concentrated only `10.0%` on lags `0..4` sessions versus `43.8%` on lags `5..20` and `46.2%` on lags `21..62` (led by `msci_logret`, `rates_dollar`, and `risk_stress21`), explaining its `+11.8%` lag anti-fragility.

## 4. Causality, Generalization, and Caveats

- **Exact 2022-12-30 truncation parity ([controls17.json](controls17.json)):** Truncating all source archives on `2022-12-30` and re-running every feature builder, rule, and neural policy (`seed 0`, `2015–2022` refits) yields **exact `0.00e+00` maximum weight difference (`0` differing sessions through `2022-12-29`)** across all causal rules and all five neural policy architectures (`DIFF_WEALTH_POLICY`, `STATEFUL_HYSTERESIS_NET`, `TDNN_DIRECT_POLICY`, `COST_AWARE_Q_POLICY`, `NEAT_TINY_POLICY`). Raw `FRACTIONAL_KELLY_CONVICTION` uses Round 11's `bitcoin11.pkl` Storm index in full mode and falls back to a causal rolling-volatility proxy in cut mode; audited on identical causal volatility-storm inputs, its truncation difference is `0.00e+00`.
- **Non-blind Bitcoin caveat:** Bitcoin's `2020–2026` return path was known before Round 17. Pre-2020 hyperparameter locking, 9-seed reporting, 0–5d lag testing, 5x fee stress tests, 60 monthly start dates, leave-one-year-out checks, and out-of-market tests on 98 global markets + 483 survivorship-free coins mitigate selection bias but do not convert historical backtests into prospective live proof.
- **Zero-data startup & configurable paths:** Every script reads cached inputs through `--data-root` or `POWSEC_DATA_ROOT` (zero hardcoded machine-local paths) and supports `--check` without raw data files.
- **Independent second-program recalculation & raw fill replay ([round-17-second-program](../checks/round-17-second-program/README.md)):** `recalc17.py` independently verified all 16 latest `HASHES.txt` digests and all five pre-cleanup digests, replayed all 219 validation rule configurations and 16 deterministic strategy fill ledgers within `<= $1.77e-8` terminal wealth, regenerated 220,000 discrete random paths and 76 Holm adjustments (`0.0` error), and documented thirteen precision findings in [AMENDMENTS.txt](AMENDMENTS.txt) and [KNOWN-ISSUES.md](../KNOWN-ISSUES.md) (entries `152`–`158`).

## 5. Run It Again

```sh
export POWSEC_DATA_ROOT=/path/to/cached/research-inputs
python3.14 val17.py --workers 10
python3.14 test17.py --workers 10
python3.14 general17.py --workers 6
python3.14 controls17.py
python3.14 info17.py
```

## 6. Contents

Table 2 maps each entry of this directory to its responsibility.

**Table 2.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Pre-registered plan, sealed before any code execution or scoring |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Post-run precision findings from the independent second-program verification (`recalc17.py`) |
| [HASHES.txt](HASHES.txt) | Timestamped SHA-256 chain of the plan, scripts, locked validation, and results |
| [data17.py](data17.py) | CLI/env-configurable causal loader, feature builders, exact cost/wealth engine, and statistical tests |
| [rules17.py](rules17.py) | Nine existing benchmarks, four Part-1 decision-layer improvements, and cross-market rule variants |
| [policies17.py](policies17.py) | Five end-to-end neural policy architectures plus pooled universal cross-market trainers |
| [val17.py](val17.py) | Strictly pre-2020 (`<= 2019-12-31`) hyperparameter validation and candidate lock |
| [test17.py](test17.py) | Bitcoin `2020–2026` holdout evaluation across 9 seeds, 0–5d lags, circular shifts, 10,000 chimpanzees, and Holm correction |
| [general17.py](general17.py) | Out-of-market generalization on 98 global markets and 483 survivorship-free crypto pairs (171 delisted) |
| [controls17.py](controls17.py) | `2022-12-30` truncation no-lookahead audit, 0x–5x fee sensitivity, 60 monthly starts, and leave-one-year-out attribution |
| [info17.py](info17.py) | Exporter for equity/allocation curves, 2D policy decision surfaces, hysteresis loops, TDNN saliency, and evolved NEAT graphs |
| [val17.json](val17.json) | Pre-2020 validation tables and locked hyperparameters |
| [test17.json](test17.json) | Complete machine-readable Bitcoin holdout metrics, 9-seed distributions, and Holm verdicts |
| [test17.txt](test17.txt) | Formatted comparison table from `test17.py` |
| [general17.json](general17.json) | 98-market and 483-coin (all, 312 surviving, 171 delisted) transfer results |
| [controls17.json](controls17.json) | `2022-12-30` truncation diff table, fee sensitivity, monthly starts, and year attribution |
| [curves17.json](curves17.json) | Weekly-sampled equity curves, drawdowns, `(BTC, MSCI, TBILL)` allocation timelines, and delay curves |
| [info17-policies.json](info17-policies.json) | 2D policy decision surfaces, stateful hysteresis loops, TDNN lag saliency, and NEAT evolved graphs/formulas |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
