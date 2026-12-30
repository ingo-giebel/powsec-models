---
title: "PoW Security Models Round 18 multi-horizon neural forecasting and asset allocation"
document_type: "readme"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 18 multi-horizon neural forecasting and asset allocation

This directory holds the Round 18 (`M5` Part ii) systematic study of multi-horizon, multi-window relative-performance neural-network forecasting and causal asset allocation across Cryptocurrencies (`BTC` plus a six-coin causal basket `BTC, ETH, LTC, XRP, BCH, XLM`), Global Equities (`MSCI` World), and Short-Term US Treasuries / Cash (`TBILL` / `BIL`, with `SHY` 1–3 Year Treasury feature coverage).

Every design choice—architecture, input window `W`, forecast horizon `H`, feature tier, preprocessing, optimizer, loss, network capacity, epoch count, and rebalancing rule—was evaluated under strict pre-2020 physical data isolation (`<= 2019-12-31`, requiring every multi-month and 1-year target endpoint `t + H` and validation portfolio return to mature on or before `2019-12-31`) and sealed in [val18.json](val18.json) before running the `2020-01-02` to `2026-12-23` holdout. Note that the `2020–2026` historical window was observed in Rounds 5–17 and represents a locked historical holdout backtest rather than prospective live trading.

## 1. Executive Result and Hypothesis Verdicts

**Zero of six primary Holm-Bonferroni tests planned before the run passed (`0 / 6` at family-wise `alpha = 0.05`), even though the pre-2020-locked neural policy (`STATEFUL_HYSTERESIS_NET` at `W* = 63d, H* = 252d`) led all nine neural architectures on net-of-cost holdout wealth (`$819,563` lag-0, `$779,590` `0–5d` delay mean, `9/9` seeds beating `BUY_HOLD_BTC` `$679,308`).**

- **Why the primary family rejected (`0 / 6`):** Nested pre-2020 validation selected `STATEFUL_HYSTERESIS_NET` (`W* = 63` sessions, `H* = 252` sessions, `Tier 2` macro-stress channels, direct `cost_aware_log_utility` loss). On `2020–2026`, it outperformed `BUY_HOLD_BTC` (`+$100.3k` on `0–5d` mean wealth), `SIXTY_FORTY` (`$179.9k`), `EQUAL_WEIGHT` (`$425.2k`), and matched-`(63, 252)` linear `RIDGE_RELATIVE` (`$600.2k`, `+0.379` doublings), and achieved raw `p_shift = 0.0256` (`p_chimp = 0.0072`, beating `99.3%` of `10,000` trade-matched chimpanzees). However, under `H = 252`-overlap-guarded inference and joint 6-test Holm-Bonferroni correction, `p_Holm = 0.1535 > 0.05` (`T4`), linear `RIDGE_RELATIVE(63, 252)` achieved higher pure cross-sectional endpoint AUC (`0.679` vs. `0.597`, `T1`), `STATEFUL_HYSTERESIS_NET`'s `−66.2%` maximum drawdown exceeded `EQUAL_WEIGHT`'s `−38.7%` ceiling (`T5`), and rhythm-free annual-horizon allocation trailed the prior-round `JOINT_OR_ALARM` benchmark (`$3,281.4k` `0–5d` mean, `T6`).
- **All five mandatory methodological and causal audit controls passed ([controls18.json](controls18.json)):** (1) Unified step-local prefix-invariant simplex ledger gave `0.0` float64 difference (`$99,550.50` vs. `$99,550.50`) after step 2 between `BTC -> MSCI -> MSCI` and `BTC -> MSCI -> [0.5, 0.5, 0.0]` at zero returns (`0.0` max error across `100` random mixed prefix trials); (2) `1,575,360` 5-minute `BTC` bars (`0` missing slots, `114,387` zero-volume bars = `7.26%`) and dividend-adjusted Yahoo OHLCV passed unit tests (`107.5`, `−1.0%`), exact `(1 + r_overnight)(1 + r_intraday) = 1 + r_CC` (`< 1e-12`), and `0.00e+00` afternoon/evening perturbation non-leakage; (3) `2022-12-30` full-pipeline archive truncation produced **`0.00e+00` max feature, forecast, and portfolio-weight difference through `2022-12-29`** across all 10 models; (4) `0` pre-2020 labels matured after `2019-12-31`; and (5) shuffled-target null controls collapsed holdout AUCs to `0.472–0.512`.

Table 1 reports the six planned primary tests from Section 5 of [PLAN.txt](PLAN.txt) and [test18.json](test18.json).

**Table 1.** Bounded six-test primary Holm-Bonferroni hypothesis family on the `2020-01-02` to `2026-12-23` holdout for pre-2020-locked `STATEFUL_HYSTERESIS_NET` (`W* = 63d, H* = 252d`, 9-seed ensemble). `ID` identifies the planned test, `Hypothesis` states the comparison, `Effect` gives the observed holdout difference, `Raw p` is the overlap-guarded p-value (`guard = 252` sessions), `Holm p` is the 6-test Holm-Bonferroni adjusted p-value, and `Pass` indicates `Direction & (Holm p < 0.05)`.

| ID | Hypothesis | Effect | Raw p | Holm p | Pass |
|---|---|---:|---:|---:|---|
| `T1` | Endpoint 3-pair mean ROC-AUC: `STATEFUL_HYSTERESIS_NET(63, 252)` > `RIDGE_RELATIVE(63, 252)` | −0.0814 AUC | 0.8651 | 1.0000 | False |
| `T2` | Within-horizon path-excursion ROC-AUC: `STATEFUL_HYSTERESIS_NET(63, 252)` > `RIDGE_RELATIVE(63, 252)` | +0.0853 AUC | 0.0865 | 0.3458 | False |
| `T3` | `0–5d` delay-mean net log-wealth growth: `STATEFUL_HYSTERESIS_NET` > `RIDGE_RELATIVE(63, 252)` | +0.379 dbl | 0.1695 | 0.5084 | False |
| `T4` | Standalone timing skill: `STATEFUL_HYSTERESIS_NET` > circular shifts (`>= 252d`) & `10,000` chimpanzees | +0.630 dbl | 0.0256 | 0.1535 | False |
| `T5` | `0–5d` delay-mean wealth > best static (`BUY_HOLD_BTC`) with max DD no worse than `EQUAL_WEIGHT` | +$100.3k (DD −66.2% < −38.7%) | 0.0256 | 0.1535 | False |
| `T6` | `0–5d` delay-mean net log-wealth growth: rhythm-free `STATEFUL_HYSTERESIS_NET` > `JOINT_OR_ALARM` | −2.032 dbl | 0.9408 | 1.0000 | False |

## 2. Nine Neural Architectures and Comparators on the 2020–2026 Holdout

Across architectures, **objective alignment and position memory mattered more than temporal convolutional complexity**. Standard feedforward and tapped-delay forecasting networks (`DENSE_MLP` `AUC 0.637`, `RESNET_TABULAR` `0.632`, `SEQ2SEQ_WINDOW_TDNN` `0.607`, `PATCH_ATTENTION_NET` `0.609`) ranked 1-year relative asset winners reasonably well (`AUC > 0.60`), yet suffered `−78%` to `−86%` drawdowns and trailed `BUY_HOLD_BTC` (`$679.3k`) once translated into turnover-bearing portfolios (`$383.4k–$649.2k`). Only **`STATEFUL_HYSTERESIS_NET`** (`$819.6k`, `0–5d` `$779.6k`, `9/9` seeds beating `BTC`), **`GRU_SEQ`** (`$715.6k`, `0–5d` `$736.6k`, `0.77x/yr` turnover), and **`DIFF_WEALTH_POLICY`** (`$728.9k` lag-0, `0–5d` `$662.5k`) beat `BUY_HOLD_BTC` at lag 0.

Table 2 compares all nine neural architectures (`9`-seed ensembles at their pre-2020 locked `W, H`), linear `RIDGE_RELATIVE`, and six static or prior-round benchmarks on `$100,000` (`2020-01-02` to `2026-12-23`) through the unified step-local prefix-invariant ledger.

**Table 2.** Historical `2020–2026` holdout performance across nine neural architectures, linear Ridge, and six benchmarks. `Model` names the architecture, `(W, H)` gives pre-2020-locked window and horizon in sessions, `AUC 3-Pair` is mean pairwise endpoint AUC (`BTC>MSCI`, `BTC>TBILL`, `MSCI>TBILL`), `AUC Exc` is mean stop-free path-excursion AUC, `Lag-0 ($)` and `0–5d Mean ($)` report terminal wealth from `$100,000`, `Sharpe` is annualized excess Sharpe over `TBILL`, `Max DD` is maximum drawdown, `Turn` is annualized one-way turnover, `5x Fee ($)` is terminal wealth at quintupled transaction costs, `p_shift` and `p_chimp` are overlap-guarded circular-shift and `10,000`-chimpanzee p-values, and `Seeds > BTC` counts individual seeds beating `BUY_HOLD_BTC` at lag 0.

| Model | (W, H) | AUC 3-Pair | AUC Exc | Lag-0 ($) | 0–5d Mean ($) | Sharpe | Max DD | Turn | 5x Fee ($) | p_shift | p_chimp | Seeds > BTC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `STATEFUL_HYSTERESIS_NET` | 63, 252 | 0.597 | 0.520 | 819,563 | 779,590 | 0.87 | −66.2% | 0.99x | 762,776 | 0.0256 | 0.0072 | 9/9 |
| `DIFF_WEALTH_POLICY` | 63, 252 | 0.599 | 0.502 | 728,876 | 662,460 | 0.76 | −75.6% | 4.01x | 555,789 | 0.2678 | 0.0052 | 6/9 |
| `GRU_SEQ` | 63, 252 | 0.632 | 0.534 | 715,630 | 736,634 | 0.75 | −72.9% | 0.77x | 681,416 | 0.3221 | 0.0822 | 6/9 |
| `PATCH_ATTENTION_NET` | 63, 252 | 0.609 | 0.493 | 649,228 | 571,892 | 0.72 | −78.0% | 1.76x | 583,587 | 0.4556 | 0.0924 | 8/9 |
| `DENSE_MLP` | 63, 252 | 0.637 | 0.469 | 430,558 | 471,328 | 0.61 | −85.7% | 0.95x | 405,144 | 0.8537 | 0.3264 | 0/9 |
| `RESNET_TABULAR` | 63, 252 | 0.632 | 0.482 | 423,212 | 446,711 | 0.60 | −86.0% | 0.94x | 398,242 | 0.8785 | 0.3405 | 0/9 |
| `SEQ2SEQ_WINDOW_TDNN` | 63, 252 | 0.607 | 0.512 | 383,421 | 425,857 | 0.58 | −79.5% | 1.54x | 350,368 | 0.8545 | 0.4186 | 0/9 |
| `DILATED_MULTISCALE_TDNN` | 63, 252 | 0.577 | 0.495 | 352,433 | 408,422 | 0.56 | −76.6% | 2.20x | 308,292 | 0.8034 | 0.4791 | 1/9 |
| `CLASSIC_TDNN` | 63, 252 | 0.571 | 0.488 | 313,947 | 401,302 | 0.53 | −77.0% | 2.48x | 270,200 | 0.8657 | 0.5501 | 0/9 |
| `RIDGE_RELATIVE_MATCHED_WH` | 63, 252 | 0.679 | 0.538 | 652,989 | 600,168 | 0.72 | −77.4% | 0.73x | 617,889 | 0.3877 | 0.1085 | — |
| `RIDGE_RELATIVE_LOCKED` | 5, 252 | 0.620 | 0.512 | 633,656 | 642,874 | 0.72 | −72.1% | 0.86x | 593,186 | 0.5715 | 0.1086 | — |
| `BUY_HOLD_BTC` | static | — | — | 679,308 | 679,308 | 0.72 | −76.6% | 0.00x | 673,863 | — | — | — |
| `BUY_HOLD_MSCI` | static | — | — | 222,175 | 222,175 | 0.55 | −34.0% | 0.00x | 221,730 | — | — | — |
| `BUY_HOLD_TBILL` | static | — | — | 121,072 | 121,072 | −0.38 | −0.2% | 0.00x | 120,975 | — | — | — |
| `SIXTY_FORTY` | static | — | — | 179,918 | 179,918 | 0.56 | −20.5% | 0.07x | 179,400 | — | — | — |
| `EQUAL_WEIGHT` | static | — | — | 425,153 | 425,153 | 0.89 | −38.7% | 0.26x | 416,840 | — | — | — |
| `JOINT_OR_ALARM` | static | — | — | 4,542,809 | 3,281,440 | 1.43 | −36.4% | 5.61x | 3,042,096 | 0.0058 | 0.0004 | — |

## 3. Input Window W x Forecast Horizon H Landscape (42 Cells)

Evaluating all `7 x 6 = 42` combinations of input memory `W in {5, 21, 63, 126, 252, 504, 756}` sessions (`1w` to `3y`, using causal multi-scale bucket compression for `W >= 126`) and forecast horizon `H in {1, 5, 21, 63, 126, 252}` sessions (`1d` to `1y`) isolates three distinct horizon regimes ([test18.json](test18.json)):

1. **Next-day (`H = 1d`) forecasting fails uniformly (`AUC 0.514–0.527`):** Across every input window from `1w` (`W = 5`) to `3y` (`W = 756`), 1-day relative return ranking hovered near coin-flip chance and lost money relative to `BUY_HOLD_BTC` (`0–5d` mean `$413k–$599k` vs. `$679k`) due to fee drag and short-horizon noise.
2. **Weekly-to-monthly (`H = 5d..21d`) momentum peaks at short-to-medium lookbacks (`W = 21d..63d`):** At `(W = 21d, H = 21d)`, `STATEFUL_HYSTERESIS_NET` reached **`$1,002k` `0–5d` delay-mean wealth** (`AUC 0.549`), decaying when fed stale `1y–3y` windows (`$540k–$575k` at `W = 252d, 756d`).
3. **Multi-quarter (`H = 63d..252d`) relative performance benefits from 2-year macro-cycle memory (`W = 504d`), but 3-year (`W = 756d`) over-smoothing degrades:** At `W = 504d` (`2y`), holdout 3-pair AUC rose with horizon from `0.527` (`1d`), with a small dip at `21d` (`0.536`), to `0.603` (`63d`), `0.663` (`126d`, `$979k` `0–5d` wealth), and `0.861` (`252d`, `$853k` `0–5d` wealth), before dropping back to `0.526` (`$383k`) at `W = 756d`. Because strict pre-2020 validation (`t + H <= 2019-12-31`) had limited post-warmup 2-year macro cycles prior to 2019, pre-2020 validation locked `W* = 63d, H* = 252d` (`$780k` `0–5d` wealth) rather than the ex-post `(21, 21)` or `(504, 126)` maxima—illustrating why pre-2020 locking is essential to avoid hindsight grid selection.

Table 3 presents the complete `7 x 6` historical holdout matrix for `STATEFUL_HYSTERESIS_NET`.

**Table 3.** Complete `7 x 6` (`42`-cell) holdout matrix across input windows `W` and forecast horizons `H` (`2020–2026`, `STATEFUL_HYSTERESIS_NET`). `Window W` gives causal history length in trading sessions, and columns `H=1d` through `H=252d` report `mean_3pair_AUC / 0–5d_mean_wealth_$k` for each forecast horizon.

| Window W | H=1d | H=5d | H=21d | H=63d | H=126d | H=252d |
|---|---:|---:|---:|---:|---:|---:|
| `W=5d` (1w) | 0.514 / $520k | 0.534 / $683k | 0.535 / $856k | 0.534 / $848k | 0.517 / $700k | 0.581 / $727k |
| `W=21d` (1m) | 0.524 / $574k | 0.541 / $859k | 0.549 / $1,002k | 0.531 / $848k | 0.485 / $652k | 0.535 / $785k |
| `W=63d` (1q) | 0.524 / $599k | 0.537 / $805k | 0.514 / $870k | 0.494 / $729k | 0.444 / $578k | 0.597 / $780k |
| `W=126d` (6m) | 0.516 / $528k | 0.540 / $701k | 0.506 / $657k | 0.531 / $575k | 0.451 / $542k | 0.435 / $753k |
| `W=252d` (1y) | 0.518 / $515k | 0.547 / $617k | 0.507 / $540k | 0.539 / $662k | 0.486 / $620k | 0.462 / $796k |
| `W=504d` (2y) | 0.527 / $569k | 0.545 / $766k | 0.536 / $790k | 0.603 / $840k | 0.663 / $979k | 0.861 / $853k |
| `W=756d` (3y) | 0.516 / $413k | 0.544 / $653k | 0.530 / $575k | 0.564 / $675k | 0.552 / $733k | 0.526 / $383k |

## 4. Nine-Axis Factorial Variations and Cross-Coin Basket Check

Controlled single-factor ablations (`39` configurations x `5` seeds on both pre-2020 validation and `2020–2026` holdout in [ablation18.json](ablation18.json)) around the locked reference (`STATEFUL_HYSTERESIS_NET`, `W = 63, H = 252`) reveal how each modeling dimension shifts historical-holdout relative forecasting and net portfolio wealth:

- **Feature Tiers (`Tier 1 -> Tier 2 -> Tier 3`):** Pure multi-asset price/volume/volatility (`Tier 1`, `12` channels) failed to beat `BUY_HOLD_BTC` (`AUC 0.440`, `0–5d` `$633.3k`). Adding core credit/stress and dollar/yield-slope indicators (`Tier 2`, `18` channels) lifted holdout AUC to `0.582` and `0–5d` wealth to `$795.1k` (and won pre-2020 validation `+0.2824`). Expanding to the full `104`-channel global economy, yields, central-bank liquidity (`M2`, `ECB M3`, net Fed liquidity), `NFCI`, `VIX/VVIX`, sentiment (`Fear & Greed`, Wikipedia attention), and cross-asset correlation panel (`Tier 3`) overfit the shorter pre-2020 sample (`+0.1385`) but delivered the strongest post-2020 macro-regime separation (**`AUC 0.701`**, excursion `AUC 0.564`, lag-0 **`$1,332,456`**, `0–5d` mean **`$1,298,471`**, `−61.4%` DD, `$1,219,515` at `5x` fees).
- **Price Representations & 5-Minute Bar-Volume-Weighted Proxy:** Across `3,766` NY-aligned `BTC` sessions (`2012–2026`), the 5-minute OHLCV bar-volume-weighted typical-price proxy deviated from `16:00 NY` daily close by a median of `93.3` bps (`mean 151.4` bps, `95th` percentile `467.9` bps). Using `5-min` bar-volume-weighted proxy features improved `0–5d` delay-mean wealth over daily close (`$805,752` vs. `$795,124`), lifted path-excursion AUC (`0.530` vs. `0.510`), and lowered turnover (`0.96x` vs. `1.01x`), while executing fills at the 5-min proxy price changed terminal wealth by only `−1.0%` (`$843,470` vs. `$852,285`). Overnight-plus-intraday decomposition achieved the highest pre-2020 AUC (`0.599`) and `$808,791` `0–5d` holdout wealth, though its pure ranking AUC attenuated post-2020 (`0.429`) as institutional derivatives and ETF trading altered overnight vs. US-session crypto drift.
- **Preprocessing, Optimizers, Losses, Capacity, Epochs, and Rebalancing:**
  - *Preprocessing:* `EWMA Detrended` (`AUC 0.637`, `$1,335.8k`, `0–5d` `$1,260.9k`, `−58.5%` DD) and `Rolling 252d Rank` (`$1,240.1k`, `−55.3%` DD) improved 2020–2026 regime stationarity over `Vol-Norm` (`$869.4k`), though both scored lower pre-2020.
  - *Optimizers & Losses:* `AdamW` (`$869.4k`, `0–5d` `$795.1k`) and Sharpness-Aware Minimization `SAM` (`pre-2020 +0.2897`, `$822.8k`, `0–5d` `$771.3k`, lower turnover `0.97x`) outperformed `RMSprop` (`$743.5k`) and `SGD+Nesterov` (`$401.9k`). `Pairwise Margin Ranking` achieved the highest 3-pair ranking AUC (`0.720`) and `3-Way Cross-Entropy` achieved the highest path-excursion AUC (`0.618`), whereas `Direct Cost-Aware Relative Log-Utility` maximized net portfolio wealth (`$869.4k`).
  - *Capacity & Epochs:* Compact `2x64` networks (`$869.4k`) trained for `25` epochs beat wider/deeper models (`3x128` `$654.2k`, `4x256` `$706.0k`) and longer `60–150` epoch schedules (`$624.0k`, `$605.5k`), where longer training (`150` epochs) doubled turnover (`1.01x -> 2.29x`) and deepened drawdowns (`−65.6% -> −80.4%`); larger networks reached up to `2.19x` and `−78.8%`.
  - *Target & Rebalancing Rule:* Periodic **`Rolling H-Day` rebalancing** (`0.15x/yr` turnover) lifted endpoint wealth from `$869.4k` to **`$1,075,109`** (`0–5d` mean **`$1,065,951`**, `−60.5%` DD, `$1,057,317` at `5x` fees). Training on **Within-Horizon Path Excursion** lifted excursion AUC (`0.510 -> 0.547`) and compressed maximum drawdown to **`−55.5%`** (`excursion__rolling_H`, `$761.5k`).
- **Six-Coin Crypto Basket (`BTC, ETH, LTC, XRP, BCH, XLM`) vs. `BTC`-Only:** Replacing `BTC` with the strictly causal equal-weight available 6-coin basket yielded `$872,024` lag-0 wealth (`$765,854` `0–5d` mean) versus `$624,297` for 6-coin buy-and-hold (`+39.7%` gain over basket buy-and-hold, albeit with deeper drawdown `−71.8%` and higher turnover `1.46x` than `BTC`-only). Tested individually against `MSCI` and `TBILL`, relative neural allocation beat single-coin buy-and-hold across every altcoin in the `0–5d` mean (`ETH` `$1,226.5k` vs. `$1,216.6k` held; `LTC` `$422.5k` vs. `$107.9k`; `XRP` `$529.4k` vs. `$416.5k`; `BCH` `$357.7k` vs. `$95.1k`; `XLM` `$407.8k` vs. `$175.7k`). At lag 0, `ETH` stayed below holding (`$1,158.1k`).

Table 4 summarizes representative configurations across all nine ablation axes from [ablation18.json](ablation18.json).

**Table 4.** Nine-axis factorial variations around locked `STATEFUL_HYSTERESIS_NET` (`W = 63, H = 252`, 5-seed ensembles). `Axis` names the experimental factor, `Variation` identifies the level, `Pre-2020 Score` is the strictly pre-2020 composite validation score, `Hold AUC 3p` and `Hold AUC Exc` are `2020–2026` endpoint and path-excursion AUCs, `Lag-0 ($)` and `0–5d Mean ($)` report holdout terminal wealth, `Max DD` is maximum drawdown, `Turn` is annualized turnover, and `5x Fee ($)` is terminal wealth under `5x` costs.

| Axis | Variation | Pre-2020 Score | Hold AUC 3p | Hold AUC Exc | Lag-0 ($) | 0–5d Mean ($) | Max DD | Turn | 5x Fee ($) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Feature Tier | `tier1` (12 ch: Price/Vol/Volume) | +0.1733 | 0.440 | 0.398 | 665,625 | 633,252 | −61.6% | 1.00x | 619,966 |
| Feature Tier | `tier2` (18 ch: +Core Rates/Stress) | +0.2824 | 0.582 | 0.510 | 869,364 | 795,124 | −65.6% | 1.01x | 808,621 |
| Feature Tier | `tier3` (104 ch: +90 Macro/Sentiment) | +0.1385 | 0.701 | 0.564 | 1,332,456 | 1,298,471 | −61.4% | 1.25x | 1,219,515 |
| Price Rep | `daily_close_to_close` | +0.2824 | 0.582 | 0.510 | 869,364 | 795,124 | −65.6% | 1.01x | 808,621 |
| Price Rep | `open_close_overnight_decomp` | +0.2912 | 0.429 | 0.486 | 789,522 | 808,791 | −66.3% | 0.94x | 737,129 |
| Price Rep | `vw_proxy_5m_features_close_fills` | +0.2674 | 0.572 | 0.530 | 852,285 | 805,752 | −67.5% | 0.96x | 795,108 |
| Price Rep | `vw_proxy_5m_features_and_fills` | +0.2760 | 0.572 | 0.530 | 843,470 | 784,747 | −67.5% | 0.96x | 786,831 |
| Preprocessing | `rolling_rank` (252d quantile) | −0.0154 | 0.541 | 0.486 | 1,240,088 | 1,128,496 | −55.3% | 1.35x | 1,127,372 |
| Preprocessing | `expanding_z` | +0.2340 | 0.570 | 0.497 | 849,924 | 824,203 | −64.3% | 1.14x | 783,433 |
| Preprocessing | `ewma_detrend` (halflife 63d) | +0.0111 | 0.637 | 0.509 | 1,335,776 | 1,260,898 | −58.5% | 1.46x | 1,204,919 |
| Optimizer | `sgd_nesterov` | +0.0438 | 0.577 | 0.506 | 401,926 | 384,268 | −46.7% | 0.10x | 397,940 |
| Optimizer | `rmsprop` | +0.2508 | 0.619 | 0.515 | 743,509 | 731,099 | −76.0% | 1.08x | 687,652 |
| Optimizer | `sam` (rho = 0.05) | +0.2897 | 0.590 | 0.516 | 822,772 | 771,317 | −65.5% | 0.97x | 767,297 |
| Loss | `cross_entropy_3way` | +0.2013 | 0.620 | 0.618 | 729,307 | 710,977 | −63.0% | 0.56x | 699,065 |
| Loss | `huber_excess` | +0.1967 | 0.662 | 0.529 | 792,870 | 742,694 | −65.1% | 0.85x | 744,519 |
| Loss | `pairwise_margin` | +0.2184 | 0.720 | 0.578 | 779,651 | 769,483 | −61.7% | 0.77x | 737,664 |
| Capacity | `1x32` | +0.2001 | 0.566 | 0.502 | 540,738 | 557,784 | −52.0% | 0.39x | 524,987 |
| Capacity | `3x128` | +0.2398 | 0.523 | 0.461 | 654,178 | 636,800 | −78.8% | 1.35x | 594,274 |
| Capacity | `4x256` | +0.1753 | 0.587 | 0.508 | 705,978 | 675,549 | −77.3% | 1.77x | 625,244 |
| Capacity | `6x128_res` | +0.1744 | 0.544 | 0.458 | 786,657 | 801,947 | −74.2% | 2.19x | 677,363 |
| Epochs | `epochs_10` | +0.1531 | 0.615 | 0.523 | 504,792 | 499,804 | −45.2% | 0.30x | 492,781 |
| Epochs | `epochs_60` | +0.2453 | 0.525 | 0.497 | 624,040 | 610,907 | −78.9% | 1.44x | 563,474 |
| Epochs | `epochs_150` | +0.2330 | 0.651 | 0.553 | 605,468 | 572,152 | −80.4% | 2.29x | 517,062 |
| Target x Rule | `endpoint__rolling_H` | +0.2551 | 0.582 | 0.510 | 1,075,109 | 1,065,951 | −60.5% | 0.15x | 1,057,317 |
| Target x Rule | `excursion__conviction_hysteresis` | +0.0377 | 0.539 | 0.547 | 598,229 | 612,350 | −59.5% | 0.96x | 561,321 |
| Target x Rule | `excursion__rolling_H` | +0.3775 | 0.539 | 0.547 | 761,498 | 725,350 | −55.5% | 0.20x | 747,740 |
| Crypto Leg | `basket6` (BTC,ETH,LTC,XRP,BCH,XLM) | +0.8311 | 0.541 | 0.483 | 872,024 | 765,854 | −71.8% | 1.46x | 786,839 |

## 5. Methodological Invariants and Causal Audit Controls

Table 5 summarizes the five mandatory audit controls verified in [controls18.py](controls18.py) and recorded in [controls18.json](controls18.json).

**Table 5.** Methodological, algebraic, and causal audit controls verified in `controls18.json`. `Control` names the audit invariant, `Scope` describes the tested objects, `Observed Metric` gives the measured discrepancy or statistic, and `Status` states the pass/fail outcome.

| Control | Scope | Observed Metric | Status |
|---|---|---|---|
| `C1` Step-local prefix-invariant ledger | `BTC->MSCI->MSCI` vs. `BTC->MSCI->[0.5,0.5,0]` at zero returns (`$100k`), `100` random mixed trials, `HOLD` drift | `$99,550.50` vs. `$99,550.50` (`0.0` diff); `0.0` max random prefix diff; `0.0` `HOLD` fee | Passed |
| `C2` 5-min bar-volume-weighted proxy & decomposition | `1,575,360` 5-min `BTC` bars (`2012–2026`) + adjusted Yahoo OHLCV (`MSCI`, `SPY`, `BIL`, `SHY`) | Unit tests `107.5` & `−1.0%` exact; `0` missing slots, `114,387` zero-vol bars (`7.26%`, `4` zero-vol sessions); decomp err `< 1e-12`; `0.00e+00` afternoon & evening perturbation leak | Passed |
| `C3` `2022-12-30` full-pipeline truncation invariance | All `9` neural architectures + `RIDGE_RELATIVE` (`Tier 3`, `104` ch, `vw_proxy_5m`) cut at `2022-12-30` | `0.00e+00` max feature diff, `0.00e+00` max forecast diff, `0.00e+00` max weight diff through `2022-12-29` | Passed |
| `C4` Pre-2020 nested label maturity | All `42` `(W x H)` cells and `val18.json` folds (`H = 1..252`, e.g., `H=252` last origin `2018-12-31 -> 2019-12-31`) | `0` training or validation targets maturing after `2019-12-31` | Passed |
| `C5` Shuffled-target null control | Within-year target permutation (`5` null seeds, `H = 21d`) across all `9` neural architectures + `RIDGE_RELATIVE` | Historical-holdout 3-pair AUCs in `[0.472, 0.512]` (`<= 0.028` from `0.500` chance) | Passed |

### 5.1 Wave-2 Additive Controls and Round 17 Ledger Audit

Three additive post-lock controls are implemented in [wave2_controls18.py](wave2_controls18.py), recorded in [wave2_controls18.json](wave2_controls18.json), and sealed separately in [HASHES_WAVE2.txt](HASHES_WAVE2.txt) without touching any file in `HASHES.txt`:

1. **Multi-Cutoff Raw-Data Truncation and Extreme Post-Cutoff Corruption Invariance (`2019-12-31` and `2022-12-30`):** Materializes physically truncated raw archives (zero rows `> t_cut`) and severely corrupted raw archives (alternating `100x` / `0.01x` (`−99%`) prices, `50x` volume surges, and `+5,000 bps` (`+50.0` percentage-point) rate/macro shocks on every session `> t_cut`). Across both cutoffs and all ten models (plus locked `tier2` `STATEFUL_HYSTERESIS_NET` and `RIDGE_RELATIVE`, `tier3` `vw_proxy_5m`, and all four preprocessing scalers), Round 18 achieves **`0.0` max absolute float64 difference** through `t_cut` across raw/tier-3/5-min features, rolling/fold scalers, pre-2020 validation scores/AUCs/wealth, neural and Ridge forecasts, portfolio weights, share/unit holdings, held dollars, and step-local net wealth. Two sealed-loader boundary caveats are noted honestly: `xlm-1h.npz` begins `2020-05-28`, triggering an empty-array `IndexError` in `data18.py:536` under `2019-12-31` truncation (avoided with one pre-calendar zero-volume `NaN` sentinel at `ts = 0`), and the prior-round `causal_stress_ridge` helper (`data18.py:582`) shows a single-row end-of-archive holiday-clipping diff (`1.33e-05` on `2019-12-31`, `4.13e-05` on `2022-12-30`; `0.0` on all interior rows and under corruption).
2. **Paired Multi-Asset Horizon-Overlap Time-Block Bootstrap Sensitivity (`10,000` resamples):** Replaying `test18.json` to **`0.0` USD** parity over `2020-01-02 .. 2026-12-23` (`1,753` sessions), Table 5b reports paired circular moving time-block bootstrap differences in annualized log growth (with two-sided centered-null p-values) for `STATEFUL_HYSTERESIS_NET(63, 252)` across block lengths `L in {21, 63, 126, 252}` sessions (plus non-overlapping `L = 252` diagnostic). Differences versus `RIDGE_RELATIVE_MATCHED_WH`, `BUY_HOLD_BTC`, and `EQUAL_WEIGHT` remain positive but statistically indistinguishable from zero at every block length, while trailing `JOINT_OR_ALARM` remains statistically significant across all block lengths.

**Table 5b.** Paired circular moving time-block bootstrap (`10,000` resamples, deterministic seed) of annualized log-growth differences (`STATEFUL_HYSTERESIS_NET(63, 252)` minus comparator) on `2020–2026` daily log-wealth increments. `Series` indicates lag-0 or `0–5d` delay mean, `Diff` is the point estimate (per year), and `L = 21 / 63 / 126 / 252` report two-sided centered-null p-values (with `L = 252` percentile 95% CI and non-overlapping `L = 252` p-value).

| Comparator | Series | Diff (/yr) | p (`L=21`) | p (`L=63`) | p (`L=126`) | p (`L=252`) | 95% CI (`L=252`) | p (`L=252` non-ov) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `RIDGE_RELATIVE_MATCHED_WH` | Lag-0 | +0.0327 | 0.5758 | 0.5369 | 0.5420 | 0.5002 | [−0.0601, +0.1278] | 0.5437 |
| `RIDGE_RELATIVE_MATCHED_WH` | 0–5d mean | +0.0377 | 0.5202 | 0.4921 | 0.4855 | 0.4404 | [−0.0555, +0.1323] | 0.4592 |
| `BUY_HOLD_BTC` | Lag-0 | +0.0270 | 0.7437 | 0.7198 | 0.7047 | 0.7056 | [−0.1026, +0.1639] | 0.8021 |
| `BUY_HOLD_BTC` | 0–5d mean | +0.0197 | 0.8092 | 0.8067 | 0.7783 | 0.7869 | [−0.1119, +0.1598] | 0.8304 |
| `EQUAL_WEIGHT` | Lag-0 | +0.0943 | 0.2696 | 0.3537 | 0.3750 | 0.4097 | [−0.1148, +0.3238] | 0.4477 |
| `EQUAL_WEIGHT` | 0–5d mean | +0.0871 | 0.3131 | 0.3996 | 0.4350 | 0.4477 | [−0.1313, +0.3169] | 0.5099 |
| `JOINT_OR_ALARM` | Lag-0 | −0.2462 | 0.0163 | 0.0243 | 0.0058 | 0.0020 | [−0.4101, −0.0948] | 0.0065 |
| `JOINT_OR_ALARM` | 0–5d mean | −0.2025 | 0.0306 | 0.0334 | 0.0070 | 0.0006 | [−0.3225, −0.0862] | 0.0027 |

3. **Empirical Audit of Round 17 `data17.py:433–494` (`is_discrete_weights` / `wealth_discrete` / `wealth_weights`):** In Round 17's synthetic three-step zero-return test from `$100,000`, `BTC -> MSCI -> MSCI` (`is_discrete_weights == True`) takes `wealth_discrete` and yields **`$99,550.5998`** at step 2 via `(1 − c_0)(1 − c_1)`, whereas `BTC -> MSCI -> [0.5, 0.5, 0.0]` (`is_discrete_weights == False`) takes the continuous branch and yields **`$99,550.5000`** via `1 − (c_0 + c_1)` — a **`$0.0998` (`0.00998 bps`)** future-dependent difference from the `O(c^2)` cross-term `c_0 c_1`, versus **`$99,550.5000` (`$0.0000` difference)** under Round 18's `wealth_ledger`. Replaying all `22` published Round 17 strategies from `test17.json` (read-only; `0.0000` USD replay error across all 22; note `ablation17.json` is not present in `round-17-policy/`) with matched rebalance schedule `rebal_mask[t] = (|W[t] − W[t−1]|_1 > 1e-9)`:
   - **`9 / 22` discrete** (`Always Bitcoin`, `200-Day Moving Average`, `Stop-Loss 1.5x Swing`, `Learned Rhythm`, `Market Stress & Credit`, `Leading Rhythm+Bubble`, `Joint OR-Alarm Model`, `HYSTERESIS_DEADBAND_JOINT`, `COST_AWARE_Q_POLICY`): max terminal difference **`$177.62`** (`Joint OR-Alarm Model`, `$4,542,986.64` vs. `$4,542,809.02`, `+0.3910 bps`) and max relative difference **`0.5915 bps`** (`Market Stress & Credit`, `+$152.71`), purely from the `O(c^2)` cross-term.
   - **`13 / 22` fractional**: the `7` deterministic fractional rules/benchmarks plus `NEAT_TINY_POLICY` match Round 18 to **`$0.00` (`0.0000 bps`)** under matched `rebal_mask`. The `5` PyTorch float32-softmax neural ensembles show tiny `0.003–0.154 bps` residuals (max **`$29.33`**, `STATEFUL_HYSTERESIS_SIGNALS`, `0.1487 bps`; `0.1539 bps` on `STATEFUL_HYSTERESIS_NET`, `$21.44`) because `data17.py:wealth_weights` omits `project_simplex(W)` on rows summing to `1 ± 1.12e-7`, leaking `~1e-7` equity into cash per rebalance step. (Omitting `rebal_mask` turns constant-target fractional rules into daily rebalance-to-target, tracked separately in `wave2_controls18.json`.)

## 6. Reproduce From Clean Environment

Every script resolves data exclusively through `--data-root` or `POWSEC_DATA_ROOT` (zero hardcoded machine paths) and supports `--check` zero-data startup verification:

```sh
python3.14 data18.py --check
python3.14 models18.py --check
python3.14 val18.py --check
python3.14 test18.py --check
python3.14 ablation18.py --check
python3.14 controls18.py --check
python3.14 wave2_controls18.py --check

export POWSEC_DATA_ROOT=/path/to/cached/powsec-data
python3.14 val18.py --workers 14
python3.14 test18.py --workers 14
python3.14 ablation18.py --workers 14
python3.14 controls18.py --workers 12
python3.14 wave2_controls18.py --workers 10
shasum -a 256 -c HASHES.txt
shasum -a 256 -c HASHES_WAVE2.txt
```

## Contents

Table 6 maps every file in this directory to its responsibility.

**Table 6.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Experimental protocol planned before the run; line 1 of `HASHES.txt` records its hash without a time |
| [HASHES.txt](HASHES.txt) | `shasum -a 256 -c`-verifiable SHA-256 chain of `PLAN.txt`, scripts, locked pre-2020 validation, and holdout/control outputs |
| [data18.py](data18.py) | Causal data loader, 5-min bar-volume-weighted proxy, multi-tier macro features, multi-scale windows, unified step-local ledger, and overlap-aware statistical tests |
| [models18.py](models18.py) | Nine neural network architectures, linear Ridge, static/prior-round comparators, four optimizers (including SAM), four losses, and causal rebalancing translators |
| [val18.py](val18.py) | Strictly pre-2020 (`<= 2019-12-31`, `t + H <= 2019-12-31`) nested validation and candidate lock |
| [test18.py](test18.py) | Historical `2020–2026` holdout evaluation across 9 architectures (9 seeds), 42 `W x H` cells, `0–5d` delays, `0x–5x` fees, and 6 Holm-Bonferroni primary tests |
| [ablation18.py](ablation18.py) | Nine-axis factorial variations (tiers, 5-min proxy, preprocessing, optimizers, losses, depth/width, epochs, target x rebalancing, and 6-coin crypto basket) |
| [controls18.py](controls18.py) | Mandatory prefix-invariance regression assertion, 5-min proxy & evening non-leakage audit, `2022-12-30` truncation invariance, pre-2020 maturity audit, and shuffled-target null controls |
| [val18.json](val18.json) | Pre-2020 validation grids, variation screens, and locked `(ARCH*, W*, H*)` configuration |
| [test18.json](test18.json) | Machine-readable `2020–2026` holdout metrics, 9-seed distributions, `42`-cell `W x H` grids, and 6-test Holm verdicts |
| [test18.txt](test18.txt) | Plain-text holdout comparison and `W x H` summary matrix generated by `test18.py` |
| [ablation18.json](ablation18.json) | Complete machine-readable pre-2020 and `2020–2026` metrics across all 39 nine-axis factorial configurations |
| [controls18.json](controls18.json) | Complete machine-readable verification report for all five mandatory audit and causality controls |
| [wave2_controls18.py](wave2_controls18.py) | Additive Wave-2 controls: multi-cutoff raw truncation and extreme post-cutoff corruption invariance, paired horizon-overlap block-bootstrap sensitivity, and full 22-strategy Round 17 ledger audit |
| [wave2_controls18.json](wave2_controls18.json) | Complete machine-readable report for all three additive Wave-2 controls |
| [HASHES_WAVE2.txt](HASHES_WAVE2.txt) | Separate `shasum -a 256 -c`-verifiable SHA-256 seal covering `wave2_controls18.py` and `wave2_controls18.json` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
