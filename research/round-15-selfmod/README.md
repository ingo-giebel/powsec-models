---
title: "PoW Security Models research round 15, networks that change while learning"
document_type: "readme"
status: "current"
version: "0.2.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models research round 15, networks that change while learning

**None of the four primary tests passed.** The selected network ranked equity crashes better than a simple volatility model in the historical sample, but the difference was uncertain. It gave up growth to soften equity losses. On coins it ranked storms worse than chance and took more risk than a constant allocation of the same average size, measured by Bitcoin drawdown.

## 1. Decision

[The plan](PLAN.txt) fixed the five designs, the candidate rule and one Holm family before the new runs. These are historical holdouts for this round, not unseen market history. On 72,698 US validation cases in 1960–1989, `MODULAR_SPLIT` lost the fewest bits of the five new networks. **All five lost to `SWING` on validation log score.** The router lost 0.00064 bits per case; the earlier `PLASTIC` control saved 0.00737. Only the five new designs were eligible. Neither the selection nor the tuning changed after validation.

Table 1 reports the four primary tests for that one router. Higher AUC is better; less negative drawdown is better. The protection comparator is the constant mean share for each series or delay, not the volatility model. Its timing test rotates the strategy, not the comparator.

**Table 1.** Historical test results. One-sided p-values; Holm at 5% across four tests.

| Test | Router | Comparator | Raw p | Holm p |
|---|---:|---:|---:|---:|
| 54 equity series, AUC | 0.6857 | 0.6683 | 0.0785 | 0.2354 |
| Equity drawdown | −52.47% | −60.18% | 0.0344 | 0.1376 |
| Six coins, AUC | 0.3964 | 0.5054 | 0.9865 | 1.0000 |
| Bitcoin drawdown | −75.18% | −63.62% | 0.9590 | 1.0000 |

- **Equities:** 98,867 cases, +0.00843 bits per case versus `SWING`. The paired calendar-year bootstrap interval for the AUC gain was −0.0067 to +0.0418. Mean cumulative log growth was 2.898 versus 3.040 at matched exposure and 3.274 always invested. The 1,699 strictly common shifts gave p = 0.00059 rather than 0.0344 over all 1,830 Round 12 offsets; neither result removes the growth shortfall.
- **World:** AUC 0.7093 versus 0.6607, but the router's last warning at each retrospective peak was only 0.54, 0.92, 0.48, 0.62, 0.42 and 0.45 times the US training rate. None crossed the rule's reference level. Two declines took longer than 63 sessions. The simulated $100,000 ended at $1,379,740 versus $1,524,265 matched and $2,025,711 held. This is the French Developed World series, not an investable fund.
- **Coins:** 14,603 daily cases; −0.20799 bits per case. The router trailed `SWING` on each of BTC, ETH, LTC, XRP, BCH and XLM. On 482,069 cases from 477 other eligible Binance series, AUC was 0.4627 versus 0.5190. On 141,739 of those cases from 169 series marked `BREAK`, it was 0.4513 versus 0.5112. No transfer outcome trained a model.
- **Bitcoin:** Jan 2, 2020 through Dec 23, 2026. Mean terminal wealth over the six execution delays was $184,621 versus $391,777 for `SWING`, $521,109 matched and $675,030 held. Every delay trailed the matched share ($174,601–$203,437 for the router). Mean log growth was 0.612 versus 1.651 matched. At no extra delay the router bought 43 times including entry, sold 49 times and held on 2,455 days. The result is a shortfall of $490,410 against buy-and-hold despite a nominal profit.

[The full table](test15.txt) includes all secondary comparisons. `EVOLUTION` remained the highest pooled equity AUC (0.6934). `HYPERNET` led the five new designs there (0.6861), while `MORPHACT` led them on six coins (0.4314). These are retrospective rankings, not substitutes for the selected candidate. The timing and bootstrap tests are approximate, especially with just seven crypto years and overlapping outcomes.

## 2. What changed inside the networks

Table 2 summarizes all 12 members at the final equity (2025) and crypto (2026) refits. Counts distinguish allocated trainable scalars per member from active edges or units. A change to a masked slot does not resize its tensor.

**Table 2.** Structural measurements. Ranges span members; lifecycle totals sum across members.

| Design | Allocated | Equities | Crypto |
|---|---:|---|---|
| `HYPERNET` | 892 | Mean rank-one weight change norm 0.362 | 1.206 |
| `FASTWEIGHT` | 685 | Mean Oja trace norm 2.055 | 4.226 |
| `SELFSURGERY` | 697 | 13–23 units, 170–298 input edges, 163 splits, 28 prunes, 25 resets | 18–24 units, 229–323 edges, 179 splits, 21 prunes, 23 resets |
| `MORPHACT` | 977 | 116–157 of 432 edges; 62/37/27/45/21 dominant bases | 115–157 edges; 35/34/49/44/30 dominant bases |
| `MODULAR_SPLIT` | 1,212 | 3–6 specialists, 92 splits, 62 prunes; 606–1,212 active parameters | 3–5 specialists, 95 splits, 66 prunes; 606–1,010 active parameters |

Basis order is linear, tanh, ReLU, sine, Gaussian. Gates are binary with a straight-through gradient; the bases mix continuously. The hypernetwork adds a context-dependent outer product. The fast weights carry differentiable input and output traces within a rolling six-observation window, not unlimited memory. Surgery uses minibatch gradient variance and activation times outgoing weight; the router uses traffic-weighted expert losses and removes low-traffic specialists. Reused slots retain Adam state. The [plot data](info15-structures.json) include signed input hubs, final basis mixtures, lifecycle histories, traffic, parameter counts and per-refit summaries. Norms and traffic use the first 1,024 decisions in series-major order, not a representative sample of regimes.

Learning did change the networks. That does not establish that the changes caused the scores. The equity ranking improved without high warnings at the six peaks; on crypto, the much larger context and fast-weight changes did not produce better rankings. There is no matched mechanism-removal or frozen-twin experiment here (the paired bootstrap interval in Section 1 compares the selected router against the volatility rule `SWING`, whereas matched static-topology twins were introduced in Round 19).

## 3. Protocol and limits

- **Equities:** rebuild 27 features from French daily returns starting in 1926. Every fifth US session, forecast a close down at least 10% within 63 native sessions. Only 50 US training series, completed outcomes before each five-year cut. Use archived Round 12 control forecasts including continuous `PLASTIC`. All four controls reproduce Round 12 pooled AUC exactly and protection growth and drawdown within 1e-14. Regional data use same-date US structure; the simulation fills on the next US close, not each region's own trading calendar.
- **Crypto:** annual training on daily Binance closes; storm threshold and gap/exclusion conventions from Round 11, but retain weekends. The volatility scale is the square root of 21 times the exponentially weighted mean squared daily log return. Inputs are 13 own features, 13 BTC features and log trailing 21-day mean cross-sectional return dispersion. The first 504 observations are effectively warm-up. Missing history in the six-step trace is zero after scaling. The delisted subset uses final status only for reporting. Final windows require a subsequent close and 30 elapsed calendar days, not a fictional loss at delisting. This can understate economic losses. Symbol classifications and published histories are retrospective, not vintage archives.
- **Controls:** crypto `DENSE` stops on the last 15% of the pre-cut calendar with a 30-day purge. `PLASTIC` replays completed outcomes with a 30-day wait and freezes the final weights for the year. `EVOLUTION` duplicates the six training series to fit its 12-series sampler. These use four members versus twelve for the new learners. The comparison does not isolate computational budget.
- **Execution:** target the smaller of one and training rate divided by forecast risk. Move only at a change of at least 0.2. Equities charge 5 basis points per unit change after entry, remainder in bills. BTC moves into cash at zero yield, charging 10 basis points per unit including entry, next close plus zero to five daily delays. No drift-rebalancing costs, terminal liquidation, taxes or impact. Drawdowns transform mean worst log drawdowns back to percentages; end balances use arithmetic means. Matched exposure is an ex-post diagnostic.
- **Checks:** each new learner reproduced 88,060 equity and 36,116 crypto log odds through 2021 exactly after truncating all sources before 2022 and retraining. The [control report](controls15.json) includes a single held-out label permutation per panel, not a shuffled-training study. AUC ranged from 0.4995–0.5009 on equities, 0.5025–0.5096 on six coins and 0.4989–0.5005 on transfer. This checks scoring alignment, not data revisions or past research selection.

## 4. Reproduce

Run in this directory with Python 3.14 and the versions in [the input manifest](inputs15.json). Supply a trusted local cache root containing the listed extracted French tables, Round 12 forecast pickles and Round 11 coin file. Never load untrusted pickles. The scripts use the adjacent Round 12 source. Outputs are rewritten in place; use a disposable checkout. Intermediate folds and forecasts go to `scratch/r15` at repository root by default; override with `--work` and reduce parallelism with `--jobs`. Use `--data-dir` instead of `POWSEC_DATA` if preferred.

```sh
export POWSEC_DATA=/path/to/cache
shasum -a 256 -c HASHES.txt
for script in val15 test15 crypto15 controls15 info15; do
  python3.14 -B "$script.py" || exit 1
done
shasum -a 256 -c HASHES.txt
```

Without a data root, or with `--check-start`, the scripts perform no experiment. [Validation](val15.json) fixes the candidate before [equity](test15.json) or [crypto](crypto15.json) scoring; `controls15.py` combines them for the primary decision. The first line of [the checksums](HASHES.txt) seals the plan. A digest records content, not independent evidence of time. An independent [second program](../checks/round-15-second-program/README.md) (`recalc15.py`) verified all 15 seals, all 10 raw input digests, all reconstructed 27-feature panels, and every published score with `0.0` maximum discrepancy; [AMENDMENTS.txt](AMENDMENTS.txt) and [KNOWN-ISSUES.md](../KNOWN-ISSUES.md) (entries `141`–`145`) record ten post-run precision and plan-vs-code findings without altering any sealed file or the `0/4` verdict. The work is offline research only; it changes no simulation, calibration or trading system.
