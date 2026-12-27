---
title: "PoW Security Models second program for Round 19 self-organizing networks"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for Round 19 self-organizing networks

**No primary passes, either as registered or after correction (0/7).** The seven paired 95% intervals all include zero. That means no statistically resolved gain over the specified controls, not evidence that the mechanisms have exactly zero effect. The smallest adjusted mechanism p-value is 0.7013. The corrected results remain post-hoc on previously observed history.

This cross-family counter-read checks the [first run](../../round-19-selforg/PLAN.txt) (`dcc1dfd`) and [amendments](../../round-19-selforg/AMENDMENTS.txt) reported at `4eb987e`. The verifier checks 16 source and result seals and pins six external inputs before loading any pickle. Seals establish byte identity, not when the choices were made.

## Findings

- **Selection and execution.** The four independent Kohonen validation scores agree within `4.50e-15`. The winner is the 6 × 6 lattice with an L1 band of 0.08. Across all nine seeds the refitted ensemble and frozen-prototype twin differ from their sealed ensemble weights by at most `5.67e-15` and `2.89e-15`. The primary mean terminal value over delays 0–5 is $632,281 from $100,000. It beats Bitcoin at the same delays ($618,046), not immediate Bitcoin ($679,308). Even under the former comparison it fails timing after Holm (0.0683) and passes only one transfer panel. Annual ridge refits give $1,233,567 immediately and a $1,021,837 mean. These are historical simulations, not executable quotes.
- **Data and maturity.** Of 1,575,360 five-minute BTC bars, 114,387 have nonpositive volume. Three complete UTC days have no volume; use the arithmetic mean of their closes. No gaps, duplicate timestamps or incomplete days. The open-to-prior-close and close-to-open gross factors reproduce close-to-close within `2.23e-16`. The 28 states agree within `2.27e-14`; horizon-5/21/63 teachers within `1.88e-14`. No late training labels through the 2020 fit. Validation uses 1,005 return intervals, not 1,006: the final price is a mark, not another completed return.
- **Ledger.** Entry buys units net of 20/5/2 bp one-way costs. A new target clears discounted sales against gross purchases by solving for its active buy/sell set; repeated targets preserve units, not weights. The two zero-return continuations share exactly $99,550.5998 through step two (difference $0.00). Including delay and fee sweeps, the largest terminal error is below $0.000000034; maximum drawdown, annual turnover and Sharpe differences are below `6.67e-15`, `3.38e-14` and `1.80e-11`. All trade counts agree.
- **Inference.** The program recomputes 1,712 circular offsets per path at delay zero, not on the six-delay mean. It regenerates the first-run and turnover-calibrated trader draws, uses separate seven-primary Holm families for timing and random traders, and checks panel gates from reported growth and drawdown levels rather than trusting pass flags. It bootstraps the paired daily log differences averaged across delays with 10,000 circular draws of 84 full 21-session blocks (1,764 observations, not trimmed to 1,753). Interval endpoints agree within `2.02e-15`; timing, trader and paired p-values agree exactly. Neither Bitcoin reading changes the verdict.

## Physical prefix tests

For each cutoff, temporary input trees contain either no later observations or a 100-fold shock to subsequent price and volume levels. The perturbation also scales cached state inputs and applies the corresponding log-price jump to returns. Only consumed cache fields are needed; the original caches are never edited. Price marks include the cutoff; decisions run through the preceding session. Full and altered trees use the same annual locks. The isolated sealed comparator checks every benchmark, eight networks and repaired MORPHACT at seed zero for the networks. The independent program refits ridge, Kohonen and its twin, and tracks units for all paths; it also checks sealed wealth curves directly.

| Mark | Decisions | Last decision | Maximum change in primary states, scalers, decisions, units and wealth (both tests) |
| --- | ---: | --- | ---: |
| 2019-12-31 | 1,005 | 2019-12-30 | 0 |
| 2022-12-30 | 755 | 2022-12-29 | 0 |

**The external panel is not strictly shape-invariant.** XLM starts in May 2018 and is present at both cuts. Of 803 archives, 711 and 386 have empty prefixes respectively. The truncated panel retains only available segments (71 and 323 of 483), never filling from a future listing. At the second cutoff CVC loses 14 trailing stale rows and FTT loses 31 under both tests. The loader bounds forward filling by the segment's eventual last quote; a large price discontinuity after a gap also splits a segment. Thus future data can determine the availability of stale dates. Common-date universal features agree at nine decimals, and the compared cached log prices, activity flags and equity arrays are unchanged. This is not a zero-discrepancy claim for the full external calendar or a retraining of all transfer networks. Cached macro, equity and membership vintages cannot be validated by truncating the caches.

## Code counter-read

1. **D1:** Positive initial gate logits leave no dormant edge for the swap routine. All annual maximum swap counts are zero. However, minimum density is `0.998214` in 2025 and 2026, not always 1.0: trainable logits can close edges without swapping. The sparse repair opens a random subset; its extra activation parameters remain unmatched. A zero swap fraction does not freeze the logits.
2. **D2–D4:** Stacking then taking the last 1,600 rows discards early series. The 2026 first-run coin pool is XLM alone. Equity uses every other series and every tenth session despite the comment; the six observations are not a contiguous six-day outcome. In addition, the first-run teacher leaves the last `H−1` rows of each sufficiently long component at the default half allocation. The correction supplies extra forward returns and uses up to 504 mature contiguous rows per series. NEAT's original 504-row suffix is order-dependent; all-row fitness removes that cap but concatenation still introduces artificial boundaries. The panel scorer charges target differences rather than clearing drifted units, omits entry, floors portfolio losses at 95%, and compares with a fee-free constant mix. It is not the primary ledger. The six majors and equity panel use same-close decisions; the 483-coin path is delayed. Training and scoring universes overlap.
3. **D5:** The 15-session toggle fires only 51 times. Alternating by actual month produces 83 rebalances and changes the six-delay equal-thirds mean from $352,184 to $345,884.
4. **D6:** The first-run conscience is **not literally inert**. `1.5 / 36` bounds the favorable discount, not the penalty on frequent winners. During the nine-seed independent holdout refits, 53,282 training presentations select a different winner from the instantaneous unbiased argmin on the same prototypes. The largest observed pairwise bias range is 0.309. This does not estimate a no-conscience trajectory. GNG likewise uses a frequency-dependent penalty. Turning off homeostasis changes both winner selection and normalization.
5. **D7:** TDNN uses the sequence tensor and bypasses the online update branch. Identical state-switch and adaptation rows are not independent evidence. For other online heads, within-year indexing can skip labels that mature across annual boundaries.
6. **R1–R2:** The original wealth threshold is immediate Bitcoin. Both random benchmarks match switch frequency only in expectation (Bernoulli draws on `T−1` dates with denominator `T`); the correction calibrates average turnover, not each path's exact count or notional. NEAT's trader p-value rises from about 0.0064 to 0.9907. The primary ledger's repeated mean target drifts, unlike the panel constant mix.

The completed UTC bars, same-date equity close and cached macro fields need not be simultaneously tradable. Neither the annual maturity check nor unchanged prefixes establish release-time availability. The mechanistic intervals are conditional on these fitted paths and the fixed block length, not repeated model selection on new markets.

## Reproduction

Use Python 3.14 with NumPy and pandas; the full replay also requires CPU PyTorch. From this directory:

```sh
env -u POWSEC_DATA_ROOT python3.14 recalc19.py --check
shasum -a 256 -c HASHES.txt
# With POWSEC_DATA_ROOT set to the trusted cache root:
python3.14 recalc19.py --data-root "$POWSEC_DATA_ROOT"
```

For bounded runs use `--stage` once per stage in this order: `neat`, `maps`, `fast`, `torch`, `refit`, `registered`, `matched`, `2019-12-31`, `2022-12-30`, `panels2019-12-31`, `panels2022-12-30`, `finish`. Run stages serially in a disposable checkout: `recalc19.json` temporarily holds intermediate paths and is replaced by the final report. The finish stage requires identical repeated numerical results. `--check` needs no external data, tests the seals, source assertions and ledger regression, and rechecks the published gates.

The independent engine imports no Round 19 module. A separate Python process executes sealed functions for comparison and extracts otherwise unpublished daily weights. Except for Kohonen and ridge, the neural fits are sealed replays, not independent implementations. The transfer audit rebuilds the coin features, checks cached equity inputs and corrected pool sizes and re-evaluates the gate inequalities on sealed aggregate metrics. It does not recompute the underlying out-of-market neural predictions. See [the report](recalc19.json) for the numerical comparisons and [the changelog](CHANGELOG.md) for scope.
