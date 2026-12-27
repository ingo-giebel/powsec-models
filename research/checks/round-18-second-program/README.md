---
title: "PoW Security Models second program for Round 18 multi-horizon asset allocation"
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
# PoW Security Models second program for Round 18 multi-horizon asset allocation

This directory holds the independent OpenAI GPT verification of the Google Gemini [Round 18 study](../../round-18-horizons/README.md). The verifier reads the study programs as text and syntax trees. It does not import or execute them. The historical holdout was known from previous rounds; this check is not a prospective test.

## 1. Result

**The negative conclusion stands: no primary test passed joint Holm adjustment at 5%.** The selected stateful network turned $100,000 into $819,562.75 with the standard one-session execution lag and $779,590.37 on average across zero through five additional sessions. Bitcoin held throughout ended at $679,308.36. The network's 66.17% peak-to-trough loss was deeper than the equal-weight portfolio's 38.73% loss.

All 4,553 numerical comparisons passed, including 117 display-rounding checks. The maximum absolute error against full-precision values was `7.34e-12` basis points or less. All six raw and adjusted probabilities matched exactly. Across 17 strategies in each period, the program replayed 204 delay paths and 68 holdout fee scenarios.

The published JSON files contain terminal balances and summary metrics, not daily portfolio weights. The second program therefore rebuilds the locked Tier 2 channels, annual folds, nine neural ensembles, two endpoint Ridge models, the excursion Ridge comparator and six benchmarks from the cache. It fits three seeds for validation and nine for the holdout. The Joint benchmark uses cached prior-round forecasts. Other grid cells are checked for summary arithmetic and label bounds, not independently retrained. The factorial studies are not rerun.

## 2. Counter-read findings

1. **Seal scope.** All twelve entries of the [study manifest](../../round-18-horizons/HASHES.txt) verify. Its first line binds the plan; four other lines bind the JSON reports. The first line of the plan itself is a title, and none of the reports embeds the plan digest. The common manifest verifies content, not the chronology of registration.
2. **Selection boundaries.** The validation program reads a full bundle before slicing. This is not physical isolation. Both fit sites pass a truncated calendar and training cutoff. The validation ledger covers 753 intervals ending by 2019-12-31. All 42 window–horizon cells have zero late labels, including the 252-session target whose latest origin is 2018-12-31. Annual training ends before each forecast year. This does not certify publication vintages of cached inputs. The separate factor screen is not the final lock: the window screen uses the dilated network, then the best architecture–horizon pair wins.
3. **Price proxy denominator.** The 1,575,360 five-minute bars span 3,766 nonempty New York sessions. Of these, 3,765 have at least 200 bars and enter the reported close comparison. The last session, labeled 2026-12-23, has only 36 bars through 18:55 New York time on the preceding evening. The 114,387 zero-volume bars include four whole sessions that require an unweighted typical-price fallback. Median and mean deviations are 93.2957 and 151.3587 basis points. The overnight × intraday identity holds within `2.23e-16`. The control report contains the deviation statistics; the ablation report contains strategy results, not those statistics.
4. **T5 differs from the plan.** The implementation checks direction against the best static strategy, Bitcoin, but uses the larger of the lag-zero standalone shift probability and a paired delay-mean log comparison against equal weight (`0.025580` versus `0.000799`). A centered paired shift of the arithmetic six-delay wealth advantage over Bitcoin instead gives `0.180655` raw and `0.677858` adjusted. This sensitivity calculation leaves all six verdicts unchanged. The T4 random benchmark matches expected switch frequency, not exact trade counts.

## 3. Reproduction

Use Python 3.14 with NumPy, pandas and CPU PyTorch. The recorded run used NumPy 2.5.5, pandas 3.1.2 and PyTorch 2.16.0. Training can differ across numerical libraries and platforms. Run these commands from this directory. The clean check uses only repository files, NumPy and pandas. The full command reads trusted local cache files, including pickles, and rewrites `results.json`; `--data-root` overrides `POWSEC_DATA_ROOT`. The default worker count is nine.

```sh
env -u POWSEC_DATA_ROOT python3.14 recalc18.py --check
python3.14 recalc18.py --data-root "$POWSEC_DATA_ROOT" --workers 14
shasum -a 256 -c HASHES.txt
```

The fill ledger tracks asset units and daily marked values independently. It preserves units at zero fee on explicit holds. Both zero-return prefixes reach exactly $99,550.50 after the second step. Inference uses 2,000 paired block samples per AUC test, 1,250 eligible circular rotations per delay and 10,000 random portfolios. The comparison threshold is `1e-9` absolute except for printed numbers, where half a displayed unit is allowed.

## 4. Contents

Table 1 maps each file to its responsibility.

**Table 1.** Directory contents. `Entry` links the file and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc18.py](recalc18.py) | Independent source audit, training, portfolio replay and inference |
| [results.json](results.json) | Comparison counts, errors, maturity dates, reconstructed metrics and test outcomes |
| [HASHES.txt](HASHES.txt) | SHA-256 digests of the program, report and documentation |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
