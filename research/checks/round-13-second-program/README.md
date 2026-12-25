---
title: "PoW Security Models second program for exogenous macro-credit networks"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-25"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for exogenous macro-credit networks

This directory holds an independent second program for the ninth strategy test. It first ran a blind native-calendar sensitivity check from raw files before opening the production code or results (`recalc13_stepA.json`, SHA-256 `fac83832…`), then reproduced every recorded score and audited causality, calendars, market peaks, coin transfer, and the file manifest.

## 1. Result

**Neither primary test passes, and all recorded scores agree.** Every one of the `2,900` fields across `control13.json`, `val13.json`, `test13.json`, and `later13.json` agrees within `2.8×10⁻¹⁴` (run timings are metadata verified against the forecast archive rather than remeasured). All `46` Round-12 `PRICE` controls agree, with only three post-1989 `PLASTIC` runs differing by at most `2.38419×10⁻⁷` log odds.

**Blind native-calendar sensitivity check confirms the negative detection verdict.** Saved in [recalc13_stepA.json](recalc13_stepA.json) before inspecting the production programs, the independent native-session models (`12` eligible fresh countries, `21,322` native weekly test cases; `73,652` blind validation cases, or `73,046` after excluding `606` validation windows ending in `1990`) confirmed that adding macro inputs lowers out-of-sample AUC: `SWING` reached `0.671`, dynamic `PRICE` `0.686`, dynamic `MACRO` `0.613`, and dynamic `JOINT` `0.653` (`JOINT − SWING = −0.018`, `p = 0.602`; `JOINT − PRICE = −0.033`, `p = 0.136`). Fixed and logistic `JOINT` also trailed `PRICE`. Under those alternative native dates, networks, and rounded weights, exploratory dynamic `JOINT` sizing beat matched annual log growth (`0.0600` vs. `0.0584`, `p = 0.0013`), which does not rescue the pre-registered primary test.

**Code causality verified under raw truncation.** Truncating raw prices and macro sources at `1989-12-29` and `2007-10-31` left all 71 weekly input histories, missingness masks, completed targets, and refitted `DENSE` and `EVOLUTION JOINT` run-0 forecasts (`13,756` and `10,010` forecasts per model) identical with maximum change `0.0`. Truncation proves code causality rather than unrevised historical statistical releases.

**Six audit findings recorded for publication.** The review established six limitations without changing any production score (summarized in [AMENDMENTS.txt](../../round-13-strategy/AMENDMENTS.txt) section 2 and [KNOWN-ISSUES.md](../../KNOWN-ISSUES.md) entries 124–131):

1. **Stopped-runner chronology:** The archived stopped runner (`before-fix/run13.py`) computed post-1989 forecasts before writing its unread validation table (`15:33:48 CET`, SHA-256 prefixes `5d3d062b` and `3e6e3073`), though no archived test score file existed; three intermediate startup/speed edits before `15:43:07` were overwritten rather than archived, while the archived stopped runner, all 30 `INPUT-HASHES.txt` entries, and 32 of 35 `HASHES.txt` entries match byte-for-byte.
2. **Foreign session calendar:** Forward-filling the 12 fresh countries onto the US grid makes `16,091` of `21,099` windows span `56–69` local sessions and puts `555` signals (`19/580` `EVOLUTION JOINT` trades) on local holidays. On `20,543` open local dates with native 63-local-session targets (`110` flipped labels), `EVOLUTION JOINT` / `SWING` AUC is `0.648` / `0.659`. The five inherited Round-12 regions and MSCI World use same-day US structure (interpret at US close).
3. **Macro lags, scaling, and warm-up replay:** H.15 daily 3M T-bill starts in 1954 (`+1` session); monthly H.15/Moody's use `+35` calendar days (`+45` / `+90` for Shiller CPI/rate and earnings/price); early French `RF` uses `+1` session; pre-1976 2Y uses 1Y/3Y midpoint where available; `DAAA`/`DBAA` carry up to 10 rows and pair from `1986-01-03`; short-rate and rate-volatility medians roll over `2,520` sessions while credit and valuation medians expand; `PLASTIC`'s 13-week replay could draw up to 58 immature labels across early gaps, all maturing by `1944-09-15` before scored years.
4. **Protection and bootstrap conventions:** The `0.2` band is a trade-change threshold; growth tests cumulative mean log growth (`1.796` vs. `1.943`, and annualized per series also fails at `0.0520` vs. `0.0562`); JSON key `p_fall_primary` stores all-shifts `p = 0.0399` (`1,830` shifts) while `p_fall_common_shifts = 0.0212` (`1,553` common shifts, Holm `0.0425`) is the planned primary test; point AUC is exact while 2,000 paired bootstraps use 4,000 score bins.
5. **Market-peak diagnostics:** `test13.py` evaluates US Market in 1973/1987 and Kenneth French Developed World (not MSCI World) from 1998 using the last weekly forecast on or before each high. Six of the eight highs reach `−10%` within 63 sessions (`2011` and Nov `2021` French World highs lose `7.70%` and `9.96%`). On actual MSCI World peaks, March 2000 gives `1.011x`, January 2022 loses `13.87%` while still silent, and 2011 still misses.
6. **Coin transfer:** Transfer scores `283` weeks (`2021-03-22` to `2026-10-30`, `52,588` cases, `389` coins; `2015`/`2020`/`2025` snapshots score `0`/`30,109`/`22,479` cases), omits weekends (`1,643` windows end early), misses 5 of 12 exact 30% ties (`0.533463` vs. `0.533485`), implements no separate macro-stress gate, and inherits Round 12's `>=380` eventual-observation filter (changing market breadth under truncation).

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. The program reads the downloaded raw data; we do not publish them.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc13.py](recalc13.py) | Independent second program (`A`, `raw`, `money`, `equity`, `coinraw`, `coins`, `audit`, `supplement`, `B`) |
| [recalc13_stepA.json](recalc13_stepA.json) | Immutable blind native-calendar sensitivity record written before opening production code |
| [recalc13.json](recalc13.json) | Full recalculation, truncation, calendar, peak, coin, and audit result |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
