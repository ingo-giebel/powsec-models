---
title: "PoW Security Models Round 14 coupled simulation realism repair and December holdout"
document_type: "readme"
status: "current"
version: "0.2.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 14 coupled simulation realism repair and December holdout

This directory holds the Round 14 (`Track M5.2`) coupled simulation realism repair study. It tests whether adding strictly pre-cutoff-calibrated (`<= 2026-02-17T23:59:59Z`) bidirectional proportional Spot ETF creation/redemption flows and continuous within-cohort miner power-tariff dispersion to `powsec-core` (`2.2.0-alpha.1`) resolves the two dominant singularities of the `v2.1.0` February-to-December 2026 hindcast—`99.97%` Spot ETF custody depletion and `0.0 EH/s` cliff miner shutdown—and whether the repaired coupled simulator beats simple constant-persistence benchmarks on an untouched 18-day post-`M3` holdout (`2026-12-07` to `2026-12-24`).

## 1. Result

**Bounded proportional ETF flows eliminate fund depletion, but coupled feedback still collapses active mining and loses to simple persistence on three of four untouched December holdout channels.**

- **Pre-cutoff calibration (`<= 2026-02-17T23:59:59Z`) and missing miner tariff disclosures.** Zero-intercept least squares over `496` open NYSE sessions (`2024-02-26` to `2026-02-17`, after dropping `30` opening sessions lacking prior custody) yields daily proportional sensitivities `0.036924` (creations) and `0.016101` (redemptions) on trailing 10-calendar-day BTC log-returns, with capacity ceiling `etf_max_aum_btc = 2,527,282.98 BTC` (`2 x` February 17 custody). By contrast, `0` of `96` pre-cutoff public miner filings report `power_tariff_usd_per_mwh` or any substitute power-cost field, blocking `PLAN.txt` section 3.2; per [DEVIATIONS.txt](DEVIATIONS.txt) (sealed before scoring), `Miner-only` and `Both` apply the clipped semi-interquartile formula (`1/12 = 8.33%`, half-widths `3.00, 3.83, 3.92, 5.33 USD/MWh`) to the four pre-cutoff scenario tariffs as a strictly exploratory sensitivity proxy.
- **Conditioned diagnostic `2 x 2` + `10,000`-path `r2` hindcast (`2026-02-18` to `2026-12-06`, `292` days; not blind).** Replacing one-way ETF drain with bounded proportional creations and redemptions preserves `87.30%`–`87.32%` (`1,103,122`–`1,103,355 BTC`) of opening ETF custody in `etf-only-1024`, `both-1024`, and `both-10000` (vs. `0.00%` in `baseline-1024` and `miner-only-1024`), cutting signed ETF flow RMSE from `8,866.9 BTC` (`2.06x` zero-flow) to `4,613.5 BTC` (`1.07x`) in `both-10000` and to about `4,850 BTC` (`1.13x`) in the two `1,024`-path cells. Under disabled coupling links (`all_disabled` coalition, [remediated_ablation14.json](remediated_ablation14.json)), the fund-flow repair lowers network collapse from `95.31%` (`baseline-1024` and `miner-only-1024`; pre-remediation `92.19%` and `89.06%`) to `25.00%` (`etf-only-1024`) and `21.88%` (`both-1024` and `both-10000`; pre-remediation `15.63%`). Under full `all_enabled` coupling, however, fixed USD market depth (`$24B` ADV, `$2.88B` floor) against price-scaled ETF notional plus bundled two-sided square-root temporary impact (`|v|^0.50` vs. `|v|^0.65`) and creation-side depth contraction drive supercritical upper-tail rallies (`R1` spot RMSE `$39,964 -> $65,563`–`$71,253`) and deeper crash cascades: relative to the `v2.1.0` baseline (`2026-05-30`, terminal median spot `$10,350`), `100%` collapse is reached `16–17` days earlier with both repairs (`2026-05-13` in `both-1024`, `2026-05-14` in `both-10000`), `20` days earlier with the fund-flow repair alone (`2026-05-10` in `etf-only-1024`, terminal median spot `$1,276`–`$1,435` across `ETF-only` and `Both`), and `6` days later with the miner tariff-band repair alone (`2026-06-05` in `miner-only-1024`), winning only `3` of `15` benchmark rows (`4` of `15` for `miner-only-1024`).
- **Untouched post-`M3` December holdout (`2026-12-07` to `2026-12-24`, `10,000` paired unconditional paths per arm).** Initialized at empirical December 6 state without post-February parameter refitting, `Both` improves median-trajectory RMSE over `v2.1.0 Baseline` on all four channels (`spot_usd` `$1,624.65` vs. `$1,830.49`, `hashrate_ehs` `443.36` vs. `917.70 EH/s`, 14-session `etf_cumulative_btc` `15,765.59` vs. `20,340.93 BTC`, single completed epoch `555,120` vs. `686,552 s`), but loses decisively to December 6 persistence on `etf_cumulative_btc` (`1.399x`, `11,265.52 BTC`), `hashrate_ehs` (`3.097x`, `143.15 EH/s`), and `first_epoch_duration_seconds` (`3.102x`, `178,967 s`). Its small median `spot_usd` advantage over persistence (`0.988x`, `$1,624.65` vs. `$1,644.43`, paired circular block-bootstrap `p = 0.4303`) is statistically indistinguishable from noise and flips to a loss (`1.006x`, `$1,654.65` vs. `$1,644.43`) under cross-path mean scoring.

## 2. What to know before you use the files

- **Independent second-program recalculation and nine precision findings.** An [independent second program](../checks/round-14-second-program/README.md) reproduced every pre-cutoff calibration parameter, temporal-isolation test, all `75` (`5 x 15`) diagnostic hindcast cell-rows, all `27` holdout observation hashes, and all `4` holdout channel RMSEs and `6` bootstrap `p`-values with `0.0` maximum discrepancy, while documenting nine structural and contract limitations in [AMENDMENTS.txt](AMENDMENTS.txt) and [KNOWN-ISSUES.md](../KNOWN-ISSUES.md) (entries `132`–`140`).
- **Key errata and interpretation bounds (see [AMENDMENTS.txt](AMENDMENTS.txt)).** (1) `holdout.py` set December holdout `etf_max_aum_btc` to `2,322,312.6738 BTC` (`2 x` December 4 custody) rather than `2,527,282.9796 BTC` (`2 x` February 17 custody) as stated in `holdout14.json` `methods[2]`; maximum simulated holdout custody was `1,462,001.38 BTC` (`0` cap hits across `180,000` path-days, `0.0` numerical effect). (2) In the sealed runs, `engine5.rs` applied NYSE-session ETF flow slopes on all calendar days (`1.45x` / `1.29x` exposure) and bundled a `|v|^0.65 -> |v|^0.50` temporary impact switch when inflows were enabled. (3) `StrikeReplacement` (`58.1%` of opening active fleet) bills flat curtailment credit rather than the merit-order integral over `[K - delta, K + delta]`. (4) In `both-10000`, `R8 mNAV` mean RMSE (`12.076` vs. `0.0482` median pinball) reflects single-step `P_exo`/`P_close` `$100`-clamp lag. (5) The December 6 partial reset leaves February-17 miner dispatch cutoffs above opening revenue (shutting off `100%` / `93%` of active hashrate on hour 1), cold-starts trailing return/volatility buffers, and evaluates one completed epoch under `25.38%` vs. `84.28%` path completion right-censoring.
- **Compact repository packaging.** This directory retains the 27 raw December holdout observation files (`224 KB` under `observations/`), the two generated holdout scenario files (`holdout/configuration/`), and all compact numerical CSV/JSON summaries across the five diagnostic hindcast cells (`runs/<cell>/`). Regenerable backtest SVGs, multi-megabyte per-path holdout CSVs/receipts, compiled helper binaries, and run logs listed in [HASHES.txt](HASHES.txt) are omitted to keep the repository lean.

## 3. Run it again

Running `python3.14 -B research/run.py step WORK round-14-simrepair-calibrate` executes [calibrate14.py](calibrate14.py) offline against the frozen February 17 repository datasets and reproduces [calib14.json](calib14.json) and the three `scenario-*.json` files byte-for-byte. Never use a holdout replay to retune parameters.

**Use the historical executable for the sealed runs.** At run commit `b6bd961`, enabling inflows selected a two-sided square root (effective exponent `0.50`) despite `temporary_impact_exponent_nu = 0.65` in the scenario files. This affects `ETF-only` and `Both` in the hindcast and `Both` in the December holdout. The current program honors `0.65` in both modes. Running `round-14-simrepair-hindcast` or `round-14-simrepair-holdout` with a current build therefore does **not** reproduce those sealed results. Changing the exponent alone would not restore the historical attribution, because the switched-off counterfactuals have also changed. The corrected rates in [remediated_ablation14.json](remediated_ablation14.json) are separate from the sealed tables.

The following example replays `etf-only-1024` (1,024 hindcast paths, 64 paths per coalition). Use a new, full clone: commit `891ad31` first published the run inputs and tables **after** the program commit. Restore the policy and scenario from that revision without changing the historical program. `pwd -P` avoids symlinks in the dataset path.

```sh
set -e
git clone https://github.com/ingo-giebel/powsec-models.git replay
cd replay
git checkout b6bd961
REPO="$(pwd -P)"
(cd programs/rust && cargo build --locked --release -p powsec-cli)
r14=research/round-14-simrepair
git show "891ad31:$r14/policy14.json" > configuration/backtest-policy.json
git show "891ad31:$r14/scenario-etf-only.json" > configuration/scenario-etf-only.json
programs/rust/target/release/powsec-cli backtest --repo-root "$REPO" \
  --scenario configuration/scenario-etf-only.json --paths 1024 \
  --output-dir etf-only-1024 > receipt.json
shasum -a 256 etf-only-1024/*.csv
for table in etf-only-1024/*.csv; do
  git show "891ad31:$r14/runs/$table" | cmp - "$table"
done
```

Expected SHA-256 digests on `aarch64-apple-darwin` (`cmp` is silent for each byte-identical table):

```text
03626f17e7eb2d282d079195a82020b15ae0b751b896459b275c28b114f36149  etf-only-1024/early-warning-indicators.csv
065d2746b6d9a4cdfbd75a39fe68cdc9ed82ce65f2afe2c12e7b8db324e12a81  etf-only-1024/engine-ablation-shapley.csv
e694221c5ede6ef80d0012a18e6dee824338182b310acdf308df47848bed06d8  etf-only-1024/hindcast-daily-summary.csv
82a188c99930406933ee0779a120c78dcf46823fd483609f7b712dd78198f273  etf-only-1024/table3-scorecard.csv
```

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Round 14 (`M5.2`) study plan, written and sealed before any code change or run |
| [DEVIATIONS.txt](DEVIATIONS.txt) | Pre-score input-audit record documenting zero power-tariff disclosures across 96 pre-cutoff miner filings and the exploratory scenario proxy |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Post-run errata and nine precision findings from the independent second-program review |
| [HASHES.txt](HASHES.txt) | SHA-256 log of the sealed plan, deviation note, programs, raw observations, and full run workspace |
| [calibrate14.py](calibrate14.py) | Strict pre-cutoff (`<= 2026-02-17T23:59:59Z`) ETF flow sensitivity calibration and exploratory miner tariff-band generator |
| [eval14.py](eval14.py) | Runner and standard-library scorecard evaluator for the 5-cell diagnostic `r2` hindcast and December holdout |
| [holdout.py](holdout.py) | Fixed-origin December 6, 2026 state-reset builder, observation verifier, and 18-day unconditional holdout evaluator |
| [calib14.json](calib14.json) | Pre-cutoff ETF regression statistics, input SHA-256 digests, and exploratory miner tariff-band parameters |
| [policy14.json](policy14.json) | Backtest workspace policy raising retained path-day (`2,920,000`) and disk (`8 GiB`) ceilings for `10,000`-path runs |
| [scenario-etf-only.json](scenario-etf-only.json) | February 17 scenario with bidirectional proportional ETF flows enabled and step miner curtailment unchanged |
| [scenario-miner-only.json](scenario-miner-only.json) | February 17 scenario with exploratory continuous miner tariff bands enabled and `v2.1.0` one-way ETF outflows unchanged |
| [scenario-both.json](scenario-both.json) | February 17 scenario combining bidirectional proportional ETF flows and exploratory continuous miner tariff bands |
| [hindcast14.json](hindcast14.json) | Summary metrics and all 75 (`5 cells x 15 rows`) benchmark RMSE comparisons across `2026-02-18..2026-12-06` |
| [remediated_ablation14.json](remediated_ablation14.json) | Post-remediation `64`-path switched-off (`v(empty)`) and Shapley summaries across all five Round 14 cells under `D-01` and `D-02` (leaving sealed `runs/` untouched) |
| [holdout14.json](holdout14.json) | Daily trajectories, 4-channel RMSEs, and paired circular block-bootstrap `p`-values for `2026-12-07..2026-12-24` |
| [observations](observations/) | Verified raw public observation snapshots (Coinbase, Bitstamp, Farside Investors, mempool.space, Blockchair) and `sources.json` manifest for December 6–24, 2026 |
| [runs](runs/) | Per-cell `powsec-cli backtest` manifests and numerical CSV/JSON summaries across `baseline-1024`, `etf-only-1024`, `miner-only-1024`, `both-1024`, and `both-10000` |
| [holdout](holdout/) | Generated December 6, 2026 fixed-origin `baseline.json` and `both.json` scenario configurations |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
