"""Check the published research programs and run them again.

    run.py verify                          compare every file with the hashes in provenance.csv (growing live files: frozen part)
    run.py start                           show that every program starts without any data
    run.py prepare WORK [--inputs DIR] [--results]
                                           lay out programs and downloaded data as they were,
                                           with --results also the published results
    run.py list                            show the steps
    run.py step WORK NAME [NAME ...]       run steps ("offline" runs all that need no network,
                                           "networks" those that need PyTorch)
    run.py compare WORK                    compare new results with the published ones

The programs keep their original form, so they expect their original folders. WORK is a new
directory with that structure. The checks of other people's work use one more package:

    uv run --project programs/python --locked --with statsmodels==0.15.0 python research/run.py start

The networks of rounds 4 and 5 also need PyTorch and an Apple graphics chip, those of the third and
fourth strategy test PyTorch, the third also openpyxl; the risk models need a C compiler, the economic data the program pdftotext.
Without them, everything else still works.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent
FM = "forecast-models"
BUNDLE = "m3-prep/20261223-backtest-bundle-v210"
FOLD = "m4-revision/independent-read-3/fold"
DIRECTION, HORIZON, ADAPTIVE = (
    f"{FM}/round3-{n}" for n in ("direction", "horizon", "adaptive")
)
AUDIT = f"{FM}/rebuild3-b"
NEURAL, RISK, GLOBAL = (f"round4/{n}" for n in ("neural", "risk", "global"))
SECOND, AUDIT_4 = "round4/second-program", "round4/audit"
COINS, REVIEW_4 = "round4/followup-coins", "round4/review"
READ_4 = "m4-revision/independent-read-4"
UNITS = f"{READ_4}/statistics"
NETWORKS_5, VALUE_5 = "round5/neural", "round5/value"
MEMORY_5, SECOND_5 = "round5/short-memory", "round5/lead-check"
STRATEGY_5, STRATEGY_6, STRATEGY_7 = "round5/strategy", "round6", "round7"
STRATEGY_8, STRATEGY_9, STRATEGY_10 = "round8", "round9", "round10"
STRATEGY_11, STRATEGY_12, STRATEGY_13 = "round11", "round12", "round13"
SIMREPAIR_14 = "round14"
SELFMOD_15, TDNN_16, POLICY_17 = "round15", "round16", "round17"
HORIZONS_18, SELFORG_19, COUPLED_20 = "round18", "round19", "round20"
STRATEGY_AUDIT, CORRECTION = "round5/strategy-audit", "round5/audit-fold"
FITS = ["scripts/run_nets.py", "real"]
TEST_YEARS = "--years=2020,2021,2022,2023,2024,2025,2026"
COIN_YEARS = "--years=2019,2020,2021,2022,2023,2024,2025,2026"
ON_CPU = "ols,lin-seq,lin-patch,harconv-1,harconv-4,harconv-8,har10-ols,mlp-32,mlp-128,lin-ms,lin-img,level-32,level-nonet,gate-16,gate-const"
ON_GPU = "patch-60,patch-90,img-s,img-m,gru-16,gru-64"
FIRST_RUN = {"SKIP_FLAT": "0"}

# name: (folder, arguments, file for the printed output, extra environment)
OFFLINE = {
    "first-comparison": ("forecast-study", ["study.py", "../repository", f"../{BUNDLE}", "results.json"], None, {}),
    "first-comparison-posthoc": ("forecast-study", ["posthoc.py", "../repository", f"../{BUNDLE}"], "posthoc.log", {}),
    "first-comparison-corrected": ("forecast-study-r2", ["study.py", "../repository-r2", "../repository/paper/figures/inputs", "results.json"], None, {}),
    "first-comparison-corrected-posthoc": ("forecast-study-r2", ["posthoc.py", "../repository-r2", "../repository/paper/figures/inputs"], "posthoc.log", {}),
    "check-first-comparison": ("forecast-study/rebuild", ["rebuild.py"], None, {}),
    "check-first-comparison-compare": ("forecast-study/rebuild", ["compare.py"], "compare.log", {}),
    "round-1-development": (FM, ["models.py", "../repository", "results.json"], None, {}),
    "round-1-confirmation-coinbase": (FM, ["confirm.py", "../repository", "coinbase"], None, {}),
    "round-1-confirmation-bitstamp": (FM, ["confirm.py", "../repository", "bitstamp"], None, {}),
    "round-2": (FM, ["round2/run2.py"], None, {}),
    "check-price-record-2011": (f"{FM}/price-record-2011", ["round2/run2.py"], None, {}),
    "check-one-year-rules": (FOLD, ["year_benchmark.py"], None, {}),
    "check-one-year-rules-2": (FOLD, ["year_benchmark2.py"], None, {}),
    "check-rounds-1-and-2-blind": (f"{FM}/rebuild2", ["rebuild.py"], "blind.txt", {}),
    "check-rounds-1-and-2": (f"{FM}/rebuild2", ["reconciled.py"], "matched.txt", {}),
    "check-rounds-1-and-2-family": (f"{FM}/rebuild2", ["family.py"], "family.txt", {}),
    "check-rounds-1-and-2-blocks": (f"{FM}/rebuild2", ["refine.py"], "refine.txt", {}),
    "check-rounds-1-and-2-look-ahead": (f"{FM}/rebuild2", ["public_check.py"], "public.txt", {}),
    "round-3-direction": (DIRECTION, ["scripts/run.py", "real", "data", "results.json"], None, {}),
    "round-3-direction-posthoc": (DIRECTION, ["scripts/posthoc.py", "data", "posthoc.json"], None, {}),
    "round-3-direction-amended": (DIRECTION, ["scripts/amend2.py", "data", "results.json", "amend2.json"], None, {}),
    "round-3-horizon-replicate": (HORIZON, ["scripts/replicate.py"], "replication.txt", {}),
    "round-3-horizon-reach": (HORIZON, ["scripts/part1.py", "part1.json"], None, {}),
    "round-3-horizon-reach-first-run": (f"{HORIZON}-first", ["scripts/part1.py", "part1.json"], None, {}),
    "round-3-networks-first-run": (HORIZON, ["scripts/part2.py", "first-run.json"], None, FIRST_RUN),
    "round-3-networks-diagnose": (HORIZON, ["scripts/diagnose.py"], None, FIRST_RUN),
    "round-3-networks-amended": (HORIZON, ["scripts/part2.py", "amended-run.json"], None, {}),
    "round-3-networks-strict-first": (HORIZON, ["scripts/strict.py", "first-run.json", "strict-first.json"], None, FIRST_RUN),
    "round-3-networks-strict-amended": (HORIZON, ["scripts/strict.py", "amended-run.json", "strict-amended.json"], None, {}),
    "round-3-horizon-look-ahead": (HORIZON, ["scripts/lookahead.py", "lookahead.json"], None, {}),
    "round-3-horizon-extras": (HORIZON, ["scripts/extras.py"], None, {}),
    "round-3-horizon-switch": (HORIZON, ["scripts/switch.py"], None, {}),
    "round-3-adaptive": (ADAPTIVE, ["scripts/run.py", "real"], None, {}),
    "round-3-adaptive-posthoc": (ADAPTIVE, ["scripts/posthoc.py"], None, {}),
    "round-3-adaptive-look-ahead": (ADAPTIVE, ["scripts/run.py", "leak"], None, {}),
    "check-round-3-second-program": (f"{FM}/rebuild3-a", ["rebuild.py"], "rebuild.log", {}),
    "check-round-3-second-program-direction": (f"{FM}/rebuild3-a", ["direction.py"], "direction.log", {}),
    "check-round-3-second-program-difficulty": (f"{FM}/rebuild3-a", ["difficulty.py"], "difficulty.log", {}),
    "check-round-3-audit-corrections": (AUDIT, ["audit.py"], "audit.log", {}),
    "check-round-3-audit-directions": (AUDIT, ["directions.py"], "directions.log", {}),
    "check-round-3-audit-targets": (AUDIT, ["targets.py"], "targets.log", {}),
    "check-round-3-audit-risk": (AUDIT, ["risk.py"], "risk.log", {}),
    "check-round-3-audit-bands": (AUDIT, ["bands.py"], "bands.log", {}),
    "check-round-3-audit-stress": (AUDIT, ["stress.py"], "stress.log", {}),
    "check-round-3-audit-candles": (AUDIT, ["candles.py"], "candle.log", {}),
    "check-fall-one-year": (f"{READ_4}/outsider", ["fall_one_year.py"], None, {}),
    "check-swing-one-year-coinbase": (UNITS, ["scripts/check_swing_one_year.py", "coinbase"], None, {}),
    "check-swing-one-year-bitstamp": (UNITS, ["scripts/check_swing_one_year.py", "bitstamp"], None, {}),
    "check-fees-one-year": (UNITS, ["scripts/check_fees_one_year.py"], "out/check_fees_one_year.txt", {}),
    "check-first-choice-move": (UNITS, ["scripts/check_first_choice_move.py"], "out/check_first_choice_move.txt", {}),
    "check-count-tests": (UNITS, ["scripts/count_tests.py"], "out/count_tests.txt", {}),
    "check-plain-units-swing-coinbase": (UNITS, ["scripts/plain_units_swing.py", "coinbase"], "out/plain_units_swing_coinbase.txt", {}),
    "check-plain-units-swing-bitstamp": (UNITS, ["scripts/plain_units_swing.py", "bitstamp"], "out/plain_units_swing_bitstamp.txt", {}),
    "check-plain-units": (f"{UNITS}/fold", ["plain_units.py"], "plain_units.txt", {}),
    "check-plain-units-second": (f"{UNITS}/fold", ["verify.py"], "verify.txt", {}),
    "check-plain-units-second-fees": (f"{UNITS}/fold", ["verify2.py"], "verify2.txt", {}),
    "check-main-tests": (f"{READ_4}/referee", ["main_tests.py"], "main_tests.txt", {}),
    "check-joint-correction": (f"{READ_4}/referee", ["joint_correction.py"], "joint_correction.txt", {}),
    "check-warning-recount": ("simulation", ["recount.py"], "recount-output.txt", {}),
    "check-warning-recount-text": ("simulation", ["recount-stage-text.py", "--stage", "text"], "first-result-output.txt", {}),
    "check-forced-sale": ("simulation", ["impact_example.py", "../repository"], "impact_example.txt", {}),
    "round-4-risk": (RISK, ["scripts/run.py", "real"], "run1.log", {}),
    "round-4-risk-without-record": (RISK, ["scripts/run.py", "record"], "record.log", {}),
    "round-4-risk-follow-up": (RISK, ["scripts/followup.py"], None, {}),
    "round-4-risk-look-ahead": (RISK, ["scripts/run.py", "leak-real"], None, {}),
    "round-4-risk-failures": (RISK, ["scripts/failures.py"], None, {}),
    "round-4-global": (GLOBAL, ["scripts/run.py", "results-run1.json"], "run1.log", {}),
    "round-4-global-look-ahead": (GLOBAL, ["scripts/checks.py", "checks.json"], None, {}),
    "round-4-global-diagnosis": (GLOBAL, ["scripts/diag.py", "diagnosis.json"], "diagnosis.log", {}),
    "round-4-global-follow-up": (GLOBAL, ["scripts/posthoc.py"], "posthoc.log", {}),
    "round-4-global-failures": (GLOBAL, ["scripts/deliver.py"], None, {}),
    "check-round-4-risk": (SECOND, ["check_risk.py"], "check_risk.txt", {}),
    "check-round-4-global": (SECOND, ["check_global.py"], "check_global.txt", {}),
    "round-5-value-rehearsal": (VALUE_5, ["unit.py"], "sim2.log", {}),
    "round-5-value": (VALUE_5, ["swings.py", "real"], "run1.log", {}),
    "round-5-value-grid": (VALUE_5, ["grid.py"], "grid.log", {}),
    "round-5-value-thresholds": (VALUE_5, ["thresholds.py"], "thresholds.log", {}),
    "round-5-value-failures": (VALUE_5, ["assemble.py"], "assemble.log", {}),
    "check-round-5-value": (SECOND_5, ["check_value.py"], "check_value.log", {}),
    "check-round-5-value-loss": (SECOND_5, ["check_value2.py"], "check_value2.log", {}),
    "check-round-5-value-tests": (SECOND_5, ["check_value3.py"], "check_value3.log", {}),
    "check-round-5-value-grid": (SECOND_5, ["check_value4.py"], "check_value4.log", {}),
    "check-round-5-value-holding-period": (SECOND_5, ["hurdle_by_horizon.py"], "hurdle.log", {}),
    "round-5-strategy-rehearsal": (STRATEGY_5, ["unit.py"], None, {}),
    "round-5-strategy-forecasts-2019": (STRATEGY_5, ["models.py", "2019-12-31", "dev.pkl"], None, {}),
    "round-5-strategy-choice": (STRATEGY_5, ["run.py", "dev"], "dev.log", {}),
    "round-5-strategy-forecasts": (STRATEGY_5, ["models.py", "2026-12-24", "full.pkl"], None, {}),
    "round-5-strategy": (STRATEGY_5, ["run.py", "test"], "test-first-run.log", {}),
    "check-round-5-strategy": (STRATEGY_5, ["check.py"], "check.log", {}),
    "round-5-strategy-checks": (STRATEGY_5, ["robust.py", "200"], "robust.log", {}),
    "round-5-strategy-without-cycle": (STRATEGY_5, ["nocycle.py"], "nocycle.log", {}),
    "round-5-strategy-market-value": (STRATEGY_5, ["mvrv.py"], "mvrv.log", {}),
    "round-6-strategy-inputs": (STRATEGY_6, ["code/unit6.py"], None, {}),
    "round-6-strategy-forecasts": (STRATEGY_6, ["code/run6.py", "forecasts"], None, {}),
    "round-6-strategy": (STRATEGY_6, ["code/run6.py", "evaluate"], "run6.log", {}),
    "round-6-strategy-checks": (STRATEGY_6, ["code/robust6.py", "200"], "robust6.log", {}),
    "round-6-strategy-years": (STRATEGY_6, ["code/dates6.py"], "dates6.log", {}),
    "round-6-strategy-second-wave": (STRATEGY_6, ["code/wave2.py"], "wave2.log", {}),
    "round-6-strategy-leading-model": (STRATEGY_6, ["code/lead6.py"], "lead6.log", {}),
    "round-6-strategy-period": (STRATEGY_6, ["code/period6.py"], "period6.log", {}),
    "round-6-strategy-learned-period": (STRATEGY_6, ["code/learned6.py"], "learned6.log", {}),
    "round-6-strategy-rhythm": (STRATEGY_6, ["code/rhythm6.py"], "rhythm6.log", {}),
    "check-strategy-correction-fits": (CORRECTION, ["causal.py"], None, {}),
    "check-strategy-correction": (CORRECTION, ["evaluate.py"], "evaluate.log", {}),
    "check-strategy-correction-details": (CORRECTION, ["extra.py"], "extra.log", {}),
    "check-strategy-correction-curves": (CORRECTION, ["curves.py"], None, {}),
    **{f"check-strategy-audit-{name}": (STRATEGY_AUDIT, [f"{name}.py"], f"{name}.txt", {}) for name in ("alignment", "checks", "clocks", "fits", "sensitivity", "six")},
    "round-14-simrepair-calibrate": (SIMREPAIR_14, ["code/calibrate14.py", "../repository", "."], None, {}),
}  # fmt: skip
# These need PyTorch, or stored corrections of the networks that only a run with PyTorch leaves.
NETWORKS = {
    "round-4-networks-look-ahead": (NEURAL, ["scripts/leak.py", "real"], None, {}),
    "round-4-networks": (NEURAL, ["scripts/run_all.py", "real"], None, {}),
    "round-4-networks-without-record": (NEURAL, ["scripts/run_all.py", "real-no2011", "--final-only"], None, {}),
    "round-4-networks-reproduction": (NEURAL, ["scripts/reproduce.py", "real"], None, {}),
    "round-4-networks-follow-up": (NEURAL, ["scripts/posthoc.py", "real", "out/real/posthoc.json"], None, {}),
    "round-4-networks-report": (NEURAL, ["scripts/report.py", "out/real", "reasons.json"], None, {}),
    "round-4-coins-power": (SECOND, ["../followup-coins/power.py"], "../followup-coins/power.log", {}),
    "round-4-coins": (COINS, ["run.py", "../neural/out/prep-real.pkl", "results.json"], "run1.log", {}),
    "round-4-coins-sanity": (COINS, ["sanity.py"], "sanity.log", {}),
    "check-round-4-networks": (SECOND, ["check_neural.py"], "check_neural.txt", {}),
    "check-round-4-all": (SECOND, ["check_all.py"], "check_all.txt", {}),
    "check-round-4-median": (SECOND, ["explore_median.py"], "explore_median.txt", {}),
    "check-round-4-median-inputs": (SECOND, ["explore_median2.py"], "explore_median2.txt", {}),
    "check-round-4-audit-base": (AUDIT_4, ["base.py"], "base.txt", {}),
    "check-round-4-audit-fit": (AUDIT_4, ["fit.py"], "fit.txt", {}),
    "check-round-4-audit-score": (AUDIT_4, ["score.py"], "score.txt", {}),
    "check-round-4-audit-median": (AUDIT_4, ["median.py"], "median.txt", {}),
    "check-round-4-audit-paired": (AUDIT_4, ["paired.py"], "paired.txt", {}),
    "check-round-4-audit-sensitivity": (AUDIT_4, ["sensitivity.py"], "sensitivity.txt", {}),
    "check-round-4-audit-risk": (AUDIT_4, ["risk.py"], "risk.txt", {}),
    "check-round-4-audit-regimes": (AUDIT_4, ["hmm.py"], "hmm.txt", {}),
    "check-round-4-audit-macro": (AUDIT_4, ["macro.py"], "macro.txt", {}),
    "check-round-4-audit-verify": (AUDIT_4, ["verify.py"], "verify.txt", {}),
    "check-round-4-review": (REVIEW_4, ["alignment.py"], "independent.txt", {}),
    "check-round-4-review-match": (REVIEW_4, ["match.py"], "match.txt", {}),
    "check-round-4-review-figures": (REVIEW_4, ["figures.py"], "figures.txt", {}),
    "check-round-4-review-validate": (REVIEW_4, ["validate.py"], "validate.txt", {}),
    "round-5-networks-prepare": (NETWORKS_5, ["scripts/prep.py", "real"], None, {}),
    "round-5-networks-fit-cpu": (NETWORKS_5, [*FITS, "cpu", ON_CPU], None, {}),
    "round-5-networks-fit-gpu": (NETWORKS_5, [*FITS, "mps", ON_GPU], None, {}),
    "round-5-networks-family": (NETWORKS_5, ["scripts/choose_family.py", "real"], None, {}),
    "round-5-networks-large": (NETWORKS_5, ["scripts/run_pool.py", "real", "1", "pooled"], None, {}),
    "round-5-networks-large-bitcoin": (NETWORKS_5, ["scripts/run_pool.py", "real", "1", "solo"], None, {}),
    "round-5-networks": (NETWORKS_5, ["scripts/combine.py", "real"], "logs/real-combine.log", {}),
    "round-5-networks-look-ahead": (NETWORKS_5, ["scripts/leak.py", "real"], None, {}),
    "round-5-networks-shuffled-cpu": (NETWORKS_5, [*FITS, "cpu", "harconv-4,mlp-32,level-32", TEST_YEARS, "--shuffle", "--variant=shuffle"], None, {}),
    "round-5-networks-shuffled-gpu": (NETWORKS_5, [*FITS, "mps", "gru-16,patch-60,img-s", TEST_YEARS, "--shuffle", "--variant=shuffle"], None, {}),
    "round-5-networks-shuffled": (NETWORKS_5, ["scripts/post.py", "real", "shuffle"], None, {}),
    **{
        f"round-5-networks-history-{share}-{chip}": (NETWORKS_5, [*FITS, device, names, TEST_YEARS, f"--share=0.{share}", f"--variant=share{share}"], None, {})
        for share in (25, 50)
        for chip, device, names in (("cpu", "cpu", "harconv-4,mlp-32,level-32"), ("gpu", "mps", "gru-16,img-s"))
    },
    "round-5-networks-history": (NETWORKS_5, ["scripts/post.py", "real", "curve"], None, {}),
    **{
        f"round-5-networks-{coin}-{part}": (NETWORKS_5, [*FITS, device, names, COIN_YEARS, f"--coin={coin}", f"--E={members}"], None, {})
        for coin in ("eth", "ltc", "xrp", "bch", "xlm")
        for part, device, names, members in (("cpu", "cpu", "ols,mlp-32,level-32,gate-16", 5), ("gru", "mps", "gru-16", 5), ("patch", "mps", "patch-60", 3))
    },
    "round-5-networks-coins": (NETWORKS_5, ["scripts/post.py", "real", "coins", "C4", "C3"], None, {}),
    "round-5-networks-extra": (NETWORKS_5, ["scripts/extra.py"], None, {}),
    "round-5-networks-report": (NETWORKS_5, ["scripts/report.py", "real"], None, {}),
    "round-5-networks-failures": (NETWORKS_5, ["scripts/writeup.py", "real", "failures.json"], None, {}),
    "check-round-5-networks": (SECOND_5, ["check_neural.py"], "check_neural.log", {}),
    "check-round-5-networks-history": (SECOND_5, ["check_neural2.py"], "check_neural2.log", {}),
    "check-round-5-networks-index": (SECOND_5, ["check_neural3.py"], "check_neural3.log", {}),
    "check-round-5-networks-errors": (SECOND_5, ["check_neural4.py"], "check_neural4.log", {}),
    "round-5-memory": (MEMORY_5, ["run.py", "real"], "run1.log", {}),
    "round-7-strategy-inputs": (STRATEGY_7, ["code/m7.py", "2026-12-23", "full7.pkl"], None, {}),
    "round-7-strategy-indicators": (STRATEGY_7, ["code/ind7.py"], "ind7.log", {}),
    "round-7-strategy-models": (STRATEGY_7, ["code/run7.py", "full7.pkl", "z7.pkl"], "run7.log", {}),
    "round-7-strategy-networks": (STRATEGY_7, ["code/net7.py", "full7.pkl", "net7.pkl"], "net7.log", {}),
    "round-7-strategy": (STRATEGY_7, ["code/eval7.py"], "eval7.log", {}),
    "round-7-strategy-inputs-2022": (STRATEGY_7, ["code/m7.py", "2022-12-30", "cut7.pkl"], "cut7.log", {}),
    "round-7-strategy-models-2022": (STRATEGY_7, ["code/run7.py", "cut7.pkl", "z7cut.pkl"], None, {}),
    "round-7-strategy-networks-2022": (STRATEGY_7, ["code/net7.py", "cut7.pkl", "net7cut.pkl"], None, {}),
    "round-7-strategy-second-wave-2022": (STRATEGY_7, ["code/waveb.py", "cut7.pkl", "wavebcut.pkl"], None, {}),
    "round-7-strategy-second-wave-models": (STRATEGY_7, ["code/waveb.py", "full7.pkl", "waveb.pkl", "repeats"], "waveb.log", {}),
    "round-7-strategy-second-wave": (STRATEGY_7, ["code/evalb.py"], "evalb.log", {}),
    "round-7-strategy-years": (STRATEGY_7, ["code/years.py"], "years.log", {}),
    "round-7-strategy-new-coins": (STRATEGY_7, ["code/newcoins.py"], "newcoins.log", {}),
    "check-strategy-correction-coins": (CORRECTION, ["coins_outside.py"], "coins_outside.log", {}),
    "check-strategy-audit-coins": (STRATEGY_AUDIT, ["coins.py"], "coins.txt", {}),
    "check-strategy-audit-counts": (STRATEGY_AUDIT, ["counts.py"], "counts.txt", {}),
    "round-8-strategy-networks": (STRATEGY_8, ["code/nets8.py"], None, {}),
    "round-8-strategy-networks-2022": (STRATEGY_8, ["code/nets8.py", "cut7.pkl", "z7cut.pkl", "wavebcut.pkl", "nets8cut.pkl"], None, {}),
    "round-8-strategy-crude-rules": (STRATEGY_8, ["code/rules8.py"], "rules8.log", {}),
    "round-8-strategy-settings": (STRATEGY_8, ["code/grid8.py"], "grid8.log", {}),
    "round-8-strategy-combinations": (STRATEGY_8, ["code/comb8.py"], "comb8.log", {}),
    "round-8-strategy-daily-calls": (STRATEGY_8, ["code/daily8.py"], "daily8.log", {}),
    "round-8-strategy-second-wave": (STRATEGY_8, ["code/nets8b.py"], "nets8b.log", {}),
    "round-8-strategy-swing-networks": (STRATEGY_8, ["code/swing8.py"], "swing8.log", {}),
    "round-8-strategy-figures": (STRATEGY_8, ["code/export8.py"], None, {}),
    "check-round-8-daily-calls": (f"{STRATEGY_8}/check", ["recalc.py"], None, {}),
    "check-round-8-trade-close": (f"{STRATEGY_8}/check", ["entry.py"], "entry.txt", {}),
    "round-9-strategy-models": (STRATEGY_9, ["code/models9.py"], None, {}),
    "round-9-strategy-models-2022": (STRATEGY_9, ["code/models9.py", "cut"], None, {}),
    "round-9-strategy": (STRATEGY_9, ["code/eval9.py"], "eval9.log", {}),
    "round-9-strategy-coins": (STRATEGY_9, ["code/coins9.py"], "coins9.log", {}),
    "round-9-strategy-settings": (STRATEGY_9, ["code/extra9.py"], None, {}),
    "round-9-strategy-figures": (STRATEGY_9, ["code/export9.py"], None, {}),
    "check-round-9-value": (f"{STRATEGY_9}/check", ["recalc9.py"], None, {}),
    "check-round-9-cut-markets": (f"{STRATEGY_9}/check-cut", ["cutmarkets.py"], None, {}),
    "check-round-9-rhythm": (f"{STRATEGY_9}/check-cut", ["control.py"], "control.txt", {}),
    "round-10-strategy": (STRATEGY_10, ["code/joint10.py"], "joint10.log", {}),
    "round-10-strategy-markets": (STRATEGY_10, ["code/general10.py"], "general10.log", {}),
    "round-10-strategy-falls": (STRATEGY_10, ["code/falls10.py"], "falls10.log", {}),
    "round-10-strategy-best-coin": (STRATEGY_10, ["code/bestcoin10.py"], None, {}),
    "round-10-strategy-skill": (STRATEGY_10, ["code/skill10.py"], "skill10.log", {}),
    "round-10-strategy-figures": (STRATEGY_10, ["code/figdata10.py"], None, {}),
    "round-10-strategy-weights": (STRATEGY_10, ["code/weights10.py", "networks.npz"], None, {}),
    "round-10-strategy-export": (STRATEGY_10, ["code/export10.py"], None, {}),
    "check-round-10": (f"{STRATEGY_10}/check", ["recalc10.py"], None, {}),
    "round-11-strategy-claim": (STRATEGY_11, ["code/claim11.py"], "claim11.log", {}),
    "round-11-strategy": (STRATEGY_11, ["code/eval11.py"], "eval11.log", {}),
    "round-11-strategy-all-coins": (STRATEGY_11, ["code/fair11.py"], "fair11.log", {}),
    "round-11-strategy-best-coin": (STRATEGY_11, ["code/bestcoins11.py"], None, {}),
    "round-11-strategy-bitcoin": (STRATEGY_11, ["code/bitcoin11.py"], "bitcoin11.log", {}),
    "round-11-strategy-textbook": (STRATEGY_11, ["code/textbook11.py"], None, {}),
    "round-11-strategy-export": (STRATEGY_11, ["code/export11.py"], None, {}),
    "check-round-11": (f"{STRATEGY_11}/check", ["recalc11.py"], None, {}),
    "check-round-11-second-pass": (f"{STRATEGY_11}/check", ["recalc11d.py"], None, {}),
    "round-12-strategy-inputs": (STRATEGY_12, ["code/build12.py"], None, {}),
    "round-12-strategy-validation": (STRATEGY_12, ["code/run12.py", "val"], None, {}),
    "round-12-strategy-choice": (STRATEGY_12, ["code/val12.py"], "val12.log", {}),
    "round-12-strategy-training": (STRATEGY_12, ["code/run12.py", "test"], None, {}),
    "round-12-strategy": (STRATEGY_12, ["code/test12.py", "test"], "test12.log", {}),
    "round-12-strategy-transfer": (STRATEGY_12, ["code/later12.py"], "later12.log", {}),
    "round-12-strategy-history": (STRATEGY_12, ["code/history12.py"], None, {}),
    "round-12-strategy-table": (STRATEGY_12, ["code/table12.py"], None, {}),
    "round-12-strategy-textbook": (STRATEGY_12, ["code/textbook12.py"], None, {}),
    "check-round-12-own": (f"{STRATEGY_12}/check", ["recalc12.py", "A"], None, {}),
    "check-round-12": (f"{STRATEGY_12}/check", ["recalc12.py", "B"], None, {}),
    "check-round-12-audit": (f"{STRATEGY_12}/check", ["recalc12.py", "C"], None, {}),
    "check-round-12-transfer": (f"{STRATEGY_12}/check", ["recalc12.py", "D"], None, {}),
    "check-round-12-sensitivity": (f"{STRATEGY_12}/check", ["recalc12.py", "E"], None, {}),
    "round-13-strategy-inputs": (STRATEGY_13, ["code/data13.py"], None, {}),
    "round-13-strategy-causal": (STRATEGY_13, ["code/causal13.py"], None, {}),
    "round-13-strategy-control": (STRATEGY_13, ["code/quick13.py"], None, {}),
    "round-13-strategy-training": (STRATEGY_13, ["code/run13.py"], "run13.log", {}),
    "round-13-strategy-choice": (STRATEGY_13, ["code/val13.py"], "val13.log", {}),
    "round-13-strategy": (STRATEGY_13, ["code/test13.py"], "test13.log", {}),
    "round-13-strategy-coins": (STRATEGY_13, ["code/coins13.py"], None, {}),
    "round-13-strategy-transfer": (STRATEGY_13, ["code/later13.py"], "later13.log", {}),
    "check-round-13-own": (f"{STRATEGY_13}/check", ["recalc13.py", "A"], None, {}),
    "check-round-13-raw": (f"{STRATEGY_13}/check", ["recalc13.py", "raw"], None, {}),
    "check-round-13-money": (f"{STRATEGY_13}/check", ["recalc13.py", "money"], None, {}),
    "check-round-13-equity": (f"{STRATEGY_13}/check", ["recalc13.py", "equity"], None, {}),
    "check-round-13-coinraw": (f"{STRATEGY_13}/check", ["recalc13.py", "coinraw"], None, {}),
    "check-round-13-coins": (f"{STRATEGY_13}/check", ["recalc13.py", "coins"], None, {}),
    "check-round-13-audit": (f"{STRATEGY_13}/check", ["recalc13.py", "audit"], None, {}),
    "check-round-13-supplement": (f"{STRATEGY_13}/check", ["recalc13.py", "supplement"], None, {}),
    "check-round-13": (f"{STRATEGY_13}/check", ["recalc13.py", "B"], None, {}),
    "round-15-selfmod-validation": (f"{SELFMOD_15}/code", ["val15.py", "--data-dir", "../..", "--work", "../work"], None, {}),
    "round-15-selfmod": (f"{SELFMOD_15}/code", ["test15.py", "--data-dir", "../..", "--work", "../work"], None, {}),
    "round-15-selfmod-crypto": (f"{SELFMOD_15}/code", ["crypto15.py", "--data-dir", "../..", "--work", "../work"], None, {}),
    "round-15-selfmod-controls": (f"{SELFMOD_15}/code", ["controls15.py", "--data-dir", "../..", "--work", "../work"], None, {}),
    "round-15-selfmod-structures": (f"{SELFMOD_15}/code", ["info15.py", "--data-dir", "../..", "--work", "../work"], None, {}),
    "check-round-15": (f"{SELFMOD_15}/check", ["recalc15.py", "--round15-dir", "../../repository/research/round-15-selfmod", "--data-dir", "../..", "--output", "recalc15.json"], None, {}),
    "round-16-tdnn-validation": (f"{TDNN_16}/code", ["val16.py", "--data-dir", "../.."], None, {}),
    "round-16-tdnn-transfer": (f"{TDNN_16}/code", ["transfer16.py", "--data-dir", "../.."], None, {}),
    "round-16-tdnn": (f"{TDNN_16}/code", ["test16.py", "--data-dir", "../.."], None, {}),
    "round-16-tdnn-controls": (f"{TDNN_16}/code", ["controls16.py", "--data-dir", "../.."], None, {}),
    "round-16-tdnn-kernels": (f"{TDNN_16}/code", ["info16.py", "--data-dir", "../.."], None, {}),
    "check-round-16": (f"{TDNN_16}/check", ["recalc16.py", "--round16-dir", "../../repository/research/round-16-tdnn", "--data-dir", "../..", "--output", "recalc16.json"], None, {}),
    "round-17-policy-validation": (f"{POLICY_17}/code", ["val17.py", "--data-root", "../.."], None, {}),
    "round-17-policy": (f"{POLICY_17}/code", ["test17.py", "--data-root", "../..", "--cache-dir", "../cache"], None, {}),
    "round-17-policy-transfer": (f"{POLICY_17}/code", ["general17.py", "--data-root", "../.."], None, {}),
    "round-17-policy-controls": (f"{POLICY_17}/code", ["controls17.py", "--data-root", "../..", "--cache-dir", "../cache"], None, {}),
    "round-17-policy-figures": (f"{POLICY_17}/code", ["info17.py", "--data-root", "../..", "--cache-dir", "../cache"], None, {}),
    "check-round-17": (f"{POLICY_17}/check", ["recalc17.py", "--round17-dir", "../../repository/research/round-17-policy", "--data-dir", "../..", "--output", "recalc17.json"], None, {}),
    "round-18-horizons-validation": (f"{HORIZONS_18}/code", ["val18.py", "--data-root", "../.."], None, {}),
    "round-18-horizons": (f"{HORIZONS_18}/code", ["test18.py", "--data-root", "../.."], None, {}),
    "round-18-horizons-ablation": (f"{HORIZONS_18}/code", ["ablation18.py", "--data-root", "../.."], None, {}),
    "round-18-horizons-controls": (f"{HORIZONS_18}/code", ["controls18.py", "--data-root", "../.."], None, {}),
    "round-18-horizons-wave2": (f"{HORIZONS_18}/code", ["wave2_controls18.py", "--data-root", "../.."], None, {}),
    "check-round-18": (f"{HORIZONS_18}/check", ["recalc18.py", "--data-root", "../.."], None, {}),
    "round-19-selforg-validation": (f"{SELFORG_19}/code", ["val19.py", "--data-root", "../.."], None, {}),
    "round-19-selforg": (f"{SELFORG_19}/code", ["test19.py", "--data-root", "../.."], None, {}),
    "round-19-selforg-ablation": (f"{SELFORG_19}/code", ["ablation19.py", "--data-root", "../.."], None, {}),
    "round-19-selforg-controls": (f"{SELFORG_19}/code", ["controls19.py", "--data-root", "../.."], None, {}),
    "round-19-selforg-correction": (f"{SELFORG_19}/code", ["correction19.py", "--data-root", "../.."], None, {}),
    "check-round-19": (f"{SELFORG_19}/check", ["recalc19.py", "--data-root", "../.."], None, {}),
}  # fmt: skip
NETWORK = {
    "round-1-fetch": (FM, ["fetch_history.py"], None, {}),
    "round-1-fetch-bitstamp": (FM, ["fetch_bitstamp.py"], None, {}),
    "round-1-later-periods": (FM, ["extend.py", "../repository"], "extend.log", {}),
    "round-1-figure-inputs": (FM, ["figure_inputs.py"], None, {}),
    "round-3-direction-fetch": (DIRECTION, ["scripts/fetch.py", "data", ".."], None, {}),
    "round-3-networks-fetch": (HORIZON, ["scripts/fetch.py"], None, {}),
    "round-3-adaptive-fetch": (ADAPTIVE, ["scripts/fetch.py"], None, {}),
    "check-difficulty-blend": (f"{READ_4}/referee", ["blend.py"], "blend.txt", {}),
    "round-4-fetch": ("round4/shared-data", ["fetch.py"], "fetch.log", {}),
    "round-4-global-fetch": (GLOBAL, ["scripts/fetch.py", "data"], None, {}),
    "round-5-networks-fetch": (NETWORKS_5, ["scripts/fetch_binance.py"], None, {}),
    "round-5-strategy-fetch": (STRATEGY_5, ["fetch.py", "data"], None, {}),
    "round-6-strategy-fetch": (STRATEGY_6, ["code/fetch.py", "data"], None, {}),
    "round-7-strategy-fetch": (STRATEGY_7, ["code/fetch7.py", "data"], None, {}),
    "round-7-strategy-fetch-more": (STRATEGY_7, ["code/fetch7b.py", "data"], None, {}),
    "round-7-strategy-fetch-jobs": (STRATEGY_7, ["code/fetch7c.py", "data"], None, {}),
    "round-11-strategy-fetch-coins": (STRATEGY_11, ["code/fetch11.py", "coins"], None, {}),
    "round-11-strategy-fetch-metrics": (STRATEGY_11, ["code/fetch11.py", "metrics"], None, {}),
    "round-11-strategy-fetch-dvol": (STRATEGY_11, ["code/fetch11.py", "dvol"], None, {}),
    "round-11-strategy-fetch-margin": (STRATEGY_11, ["code/fetch11.py", "margin"], None, {}),
    "round-12-strategy-fetch": (STRATEGY_12, ["code/fetch12.py"], None, {}),
    "round-13-strategy-fetch": (STRATEGY_13, ["code/fetch13.py"], None, {}),
}  # fmt: skip
# Full coupled Monte Carlo hindcast, 20,000-path December holdout, and workspace hash audit.
SIMULATION = {
    "round-14-simrepair-hindcast": (SIMREPAIR_14, ["code/eval14.py", "../repository", "hindcast"], None, {}),
    "round-14-simrepair-holdout": (SIMREPAIR_14, ["code/eval14.py", "../repository", "holdout"], None, {}),
    "check-round-14": (f"{SIMREPAIR_14}/check", ["recalc14.py", "--repo-root", "../../repository", "--round14-dir", ".."], None, {}),
    "round-20-coupled-prepare": (f"{COUPLED_20}/code", ["prepare_data20.py", "--out", "../work"], None, {}),
    "round-20-coupled-rust": (f"{COUPLED_20}/code", ["run20.py", "--work", "../work"], None, {}),
    "round-20-coupled-controls": (f"{COUPLED_20}/code", ["controls20.py", "--work", "../work", "--out", "../work"], None, {}),
    "check-round-20": (f"{COUPLED_20}/check", ["recalc20.py", "--data-dir", "../..", "--output", "recalc20.json"], None, {}),
}  # fmt: skip
STEPS = OFFLINE | NETWORKS | NETWORK | SIMULATION
# A program without data must stop at a missing file, argument or connection, never earlier.
STOPS = (
    "FileNotFoundError",
    "URLError",
    "IndexError",
    "StopIteration",
    "KeyError: 'height'",
    "ValueError: not enough values",
    "urlopen error",
    "returned non-zero exit status 128",  # git without the full history
)
# Packages and tools that only a few programs need. A program that stops there did not start.
NEEDS = {
    "No module named 'torch'": "needs torch",
    "No module named 'bs4'": "needs beautifulsoup4",
    "libfast": "needs a C compiler",
}
# Files that a program reads besides downloaded data.
LAID_OUT = (".py", ".c", "reasons.json", "config.json")
# Plans grew only at the end, so an earlier logged hash belongs to the first bytes of the file.
SEALS = (
    ("first-comparison/PLAN.txt", None, "5014ec7bef231e46358c1705f0bc520789278282744101f707c711e8bccbbe08"),
    ("round-1/PLAN.txt", None, "8f9e3dafde16f9483182af04e61f3de3104d29cae3b511a74e21cf27ff92fe3e"),
    ("round-1/PLAN-CONFIRMATION.txt", 1336, "e3213a0436f7a97491a245b076693ddedf659f4717c9fd0bc3c6a2868a8bd17a"),
    ("round-1/PLAN-CONFIRMATION.txt", None, "cbdfbe07648780fe68bc2e4322af8a5b0c35b3710a66eecbcf105a61562035d6"),
    ("round-2/PLAN.txt", None, "d312654d862bee4d5652dc973e1e3056df1828f5b0952a60a1c395c2a1c6013a"),
    ("round-3-direction/PLAN-FIRST-SEALED.txt", None, "3ee58794712315cd43ec0e1573e986ad8430e545896be44fcc64728400dbb79a"),
    ("round-3-direction/PLAN.txt", 13704, "88d1eb090f4b348ed765f3cb309f7f2ed33d97232d9ee1d692402351d76d2564"),
    ("round-3-horizon/PLAN.txt", 10702, "64659845a96ba099d61aa38b2f7b34c89ba3290eceed5baef82132b180fd4c7b"),
    ("round-3-horizon/PLAN.txt", 11658, "986a2ab61c1e2d7a43532c4a95bc4e047c99834124dee4588ef6486b570411f9"),
    ("round-3-horizon/PLAN.txt", 12861, "41b7bfdb9c5756492cded52dd79c644e9e460a5f602bad3c5d0efd24e42446bd"),
    ("round-4-coins/PLAN.txt", None, "78d34968845df0c67302204e116479d12b910fc3753b844176f8ba68b82bcbe8"),
    ("round-4-risk/PLAN.txt", None, "78c3c28ff5957537fade7bf6718bcbad071c3679e788f51e871109ae98e8c04d"),
    ("round-4-risk/AMENDMENTS.txt", 915, "2169e381239df2daecce7155fd0537240f1930466a7a005134ba80ea3ceb31db"),
    ("round-4-risk/AMENDMENTS.txt", None, "ce453724caba87387e4fd050c29ef9991e34700468ddde2a1617a953b5a4c0c2"),
    ("round-4-global/PLAN.txt", 14815, "81a90e1f05a434c4672d7889cf45ae80d6ea91e22ecf9c3353e5d31413b57a97"),
    ("round-4-global/PLAN.txt", 15457, "e74d357fc1cf18ccc9a9ed2e371aa569b584f727068fc9a8ff42660c543c610d"),
    ("round-4-global/PLAN.txt", None, "6d091a78e704e95c38dd68c0f5e1af2af81b0964135be95fe8568c7313d3376a"),
    ("round-5-networks/AMENDMENTS.txt", None, "abf95e8cc5e48030ad73e045af5daeac02d56f9dc905ab0eb2ae5542d0d08424"),
    ("round-5-memory/run.py", None, "33f04d267b6b2ed5e7793cafc5cee11f62c98d184e16507501b0d8a61f5906d2"),
    ("round-5-strategy/PLAN-CHECKS.txt", None, "6717dbbc276ddf2d572aa74b07d4a074f8a31658672d234d3e4fbeedd6160f11"),
    ("round-6-strategy/PLAN-B.txt", None, "ee389a8be07613c9a544eca53e89f8ad7a7ca9c1d56487cbea9b7e907817be75"),
    ("round-7-strategy/PLAN-B.txt", None, "9e47e5a0d5abf4c9725230e449a4b1929e1cf862a1f10ce74d8d6c5f589be510"),
    ("round-8-strategy/PLAN-B.txt", None, "fc12417e0decaa6b478715e35abe0e5830383d156f81da2e3b5937b14748574a"),
    ("round-13-strategy/AMENDMENTS.txt", 4068, "3dfba0b0cbf602964afeef62a2bdf20c7e6be54006c5890dd4a5c8f477878f9c"),
    ("round-14-simrepair/PLAN.txt", None, "b8f0357e9eb26b0aa44b0b62f44f57ab8b284e53ed170fd4c093a9e95aadd646"),
    ("round-14-simrepair/DEVIATIONS.txt", None, "e0b7bf4bb7617e18a57e5e8da132b148ca9471a9e069c02acdea4964db2d74fd"),
    ("round-15-selfmod/PLAN.txt", None, "3837f083b6629901b58811f8b1e98e46270d0e860d891b0d4fe397fc7ccaed15"),
    ("round-16-tdnn/PLAN.txt", None, "ed76e58582eef509e35da02e939179e57b9d81cc5f86f19ec951a2153d60abb7"),
    ("round-16-tdnn/AMENDMENTS.txt", None, "690a6b1584cdab9356227bda22c52dd86fc3347b28f5ef74f540fa1a5f384812"),
    ("round-18-horizons/PLAN.txt", None, "382dcbce02937cdc4fe78783337eeb19b5342bd90b2c8433291da70287b81372"),
    ("round-19-selforg/AMENDMENTS.txt", None, "e2744a7e05dd172a21becc945d9d26caa30d0df1a9e821631669ca3067f98a7c"),
    ("round-20-coupled-rust/PLAN.txt", None, "43a9f3ca568a65b007c6a45039faecbb7f477e178bfdb4ede5f4f048688adda0"),
)  # fmt: skip
# Live-record files grow only at the end after their frozen prefix.
LIVE_SCRATCH = (
    "strategy-live/root/",
    "strategy-live/work.pkl",
    "strategy-live/replay.pkl",
)
LIVE_PREFIXES = {
    "strategy-live/log.jsonl": 8305,
    "strategy-live/receipts.jsonl": 415,
    "strategy-live/AMENDMENTS.txt": 8369,
}
LIVE_PRE_TRADE_AMENDMENTS = (
    "strategy-live/AMENDMENTS.txt",
    4055,
    "e2c85c061342030acdd95081c6d4e84f2396d74d87b2f6774a7aa014ba114353",
)
CORRECTED = "btc-spot-and-ai-index-daily-2023-2026"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def table(name):
    with (HERE / name).open(newline="") as file:
        return list(csv.DictReader(file))


def parse_live_jsonl(rel_name, bad):
    data = (HERE / rel_name).read_bytes()
    if not data:
        bad.append(f"{rel_name}: empty file")
        return [], [], False
    if not data.endswith(b"\n"):
        bad.append(f"{rel_name}: missing final line break")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        bad.append(f"{rel_name}: invalid UTF-8")
        return [], [], False
    raw_lines = text[:-1].split("\n") if text.endswith("\n") else text.split("\n")
    parsed = []
    ok = True
    for index, raw in enumerate(raw_lines, 1):
        if not raw:
            bad.append(f"{rel_name}: blank line at line {index}")
            ok = False
            continue
        try:
            entry = json.loads(raw)
        except json.JSONDecodeError:
            bad.append(f"{rel_name}: malformed JSON at line {index}")
            ok = False
            continue
        if not isinstance(entry, dict):
            bad.append(f"{rel_name}: expected JSON object at line {index}")
            ok = False
            continue
        parsed.append(entry)
    return raw_lines, parsed, ok


def verify_live_record(bad):
    """Verify trailing newlines, line parity, JSON validity, hash chain, and receipts."""
    log_raw, log_entries, log_ok = parse_live_jsonl("strategy-live/log.jsonl", bad)
    rec_raw, rec_entries, rec_ok = parse_live_jsonl("strategy-live/receipts.jsonl", bad)
    if len(log_raw) != len(rec_raw):
        bad.append(
            "strategy-live/log.jsonl and strategy-live/receipts.jsonl: "
            f"different line counts ({len(log_raw)} and {len(rec_raw)})"
        )
    if not (log_ok and rec_ok) or len(log_entries) != len(rec_entries):
        return
    days = set()
    for index, (raw, entry, receipt) in enumerate(
        zip(log_raw, log_entries, rec_entries, strict=True)
    ):
        day = entry.get("day")
        if not isinstance(day, str) or not day:
            bad.append(f"strategy-live/log.jsonl: invalid day at line {index + 1}")
        elif day in days:
            bad.append(
                f"strategy-live/log.jsonl: duplicate day {day} at line {index + 1}"
            )
        else:
            days.add(day)
        expected_prev = digest(log_raw[index - 1].encode("utf-8")) if index else None
        if entry.get("previous", "__missing__") != expected_prev:
            bad.append(f"strategy-live/log.jsonl: chain broken at line {index + 1}")
        on_disk = receipt.get("on_disk")
        if (
            "day" not in entry
            or receipt.get("day") != entry.get("day")
            or receipt.get("sha256") != digest(raw.encode("utf-8"))
            or not isinstance(on_disk, str)
            or not on_disk
        ):
            bad.append(f"strategy-live/log.jsonl: receipt mismatch at line {index + 1}")


def verify():
    """Published bytes, and the original bytes where only the JSON indentation changed."""
    bad, rows = [], table("provenance.csv")
    for row in rows:
        data = (HERE / row["file"]).read_bytes()
        prefix = LIVE_PREFIXES.get(row["file"])
        checked = data if prefix is None else data[:prefix]
        if (prefix is not None and len(data) < prefix) or (
            digest(checked) != row["published_sha256"]
        ):
            bad.append(f"{row['file']}: differs from provenance.csv")
        if (
            row["change"] == "none"
            and row["original_sha256"] != row["published_sha256"]
        ):
            bad.append(f"{row['file']}: called unchanged, but the hashes differ")
        if row["change"] == "indentation only":
            text = json.dumps(json.loads(data), indent=1)
            if row["original_sha256"] not in (
                digest(text.encode()),
                digest(f"{text}\n".encode()),
            ):
                bad.append(f"{row['file']}: the original cannot be restored")
    known = {row["file"] for row in rows}
    own = {
        "register.json",
        "run.py",
        "register.py",
        "inputs.csv",
        "provenance.csv",
        "round-1/fetch_bitstamp.py",
        "round-5-strategy/fetch.py",
        "strategies.py",
    }
    for path in sorted(HERE.rglob("*")):
        name = path.relative_to(HERE).as_posix()
        if (
            path.is_file()
            and path.suffix not in (".md", ".pyc")
            and name not in known | own
            and not name.startswith(LIVE_SCRATCH)
        ):
            bad.append(f"{name}: not listed in provenance.csv")
    for name, size, seal in SEALS:
        if digest((HERE / name).read_bytes()[:size]) != seal:
            bad.append(
                f"{name}: the first {size or 'all'} bytes do not match the hash in PLANS.md"
            )
    amend_name, amend_size, amend_seal = LIVE_PRE_TRADE_AMENDMENTS
    amend_bytes = (HERE / amend_name).read_bytes()
    if len(amend_bytes) < amend_size or digest(amend_bytes[:amend_size]) != amend_seal:
        bad.append(
            f"{amend_name}: the first {amend_size} bytes do not match the pre-trade amendments"
        )
    verify_live_record(bad)
    print(
        "\n".join(bad)
        or f"{len(rows)} files agree with provenance.csv, {len(SEALS)} plan hashes agree"
    )
    return bool(bad)


def link(target, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(target)


def compile_risk_models(work):
    """The recursions of the risk models are written in C. Without a compiler only they fail."""
    compiler = shutil.which("cc")
    for folder in (work / part / "scripts" for part in (RISK, NETWORKS_5)):
        if compiler:
            command = [compiler, "-O2", "-shared", "-fPIC", "-o", "libfast.dylib", "fast.c", "-lm"]  # fmt: skip
            subprocess.run(command, cwd=folder, check=True)


def prepare(work, inputs=None, results=False):
    """Original folders with the programs, links to this repository and, if given, the data."""
    if work.exists() and any(work.iterdir()):
        raise SystemExit(f"{work} is not empty")
    for row in table("provenance.csv"):
        for name in filter(None, row["work_path"].split(";")):
            path = work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.name.endswith(LAID_OUT):
                path.write_bytes((HERE / row["file"]).read_bytes())
            elif results:
                path.write_bytes((HERE / row["file"]).read_bytes())
                os.utime(path, (0, 0))  # compare() must not count a copy as a result
    compile_risk_models(work)
    (work / FM / "fetch_bitstamp.py").write_bytes(
        (HERE / "round-1/fetch_bitstamp.py").read_bytes()
    )
    (work / STRATEGY_5 / "fetch.py").write_bytes(
        (HERE / "round-5-strategy/fetch.py").read_bytes()
    )
    for folder in (
        "history",
        "round3-direction/data",
        "round3-horizon/data",
        "round3-adaptive/data",
    ):
        (work / FM / folder).mkdir(parents=True, exist_ok=True)
    for folder in (
        f"{RISK}/data",
        f"{GLOBAL}/data",
        f"{NEURAL}/out",
        f"{NETWORKS_5}/out",
        f"{NETWORKS_5}/logs",
        f"{NETWORKS_5}/data/binance",
        f"{STRATEGY_5}/data",
        f"{STRATEGY_6}/data",
        f"{STRATEGY_7}/data/xlsx",
        f"{STRATEGY_11}/data",
        f"{STRATEGY_11}/check",
        f"{STRATEGY_12}/data",
        f"{STRATEGY_12}/check",
        f"{STRATEGY_13}/data/fred",
        f"{STRATEGY_13}/data/yahoo",
        f"{STRATEGY_13}/check",
        f"{SIMREPAIR_14}/logs",
        f"{SIMREPAIR_14}/check",
        f"{SELFMOD_15}/code",
        f"{SELFMOD_15}/work",
        f"{SELFMOD_15}/check",
        f"{TDNN_16}/code",
        f"{TDNN_16}/check",
        f"{POLICY_17}/code",
        f"{POLICY_17}/cache",
        f"{POLICY_17}/check",
        f"{HORIZONS_18}/code",
        f"{HORIZONS_18}/check",
        f"{SELFORG_19}/code",
        f"{SELFORG_19}/check",
        f"{COUPLED_20}/code",
        f"{COUPLED_20}/work",
        f"{COUPLED_20}/check",
    ):
        (work / folder).mkdir(parents=True, exist_ok=True)
    for name in ("PLAN.txt", "HASHES.txt"):
        (work / f"{SELFMOD_15}/code" / name).write_bytes(
            (HERE / "round-15-selfmod" / name).read_bytes()
        )
    link(REPOSITORY, work / "repository")
    link(REPOSITORY, work / "live/root/repository")
    # The first comparison read the price file under its old name; r2 corrects one day.
    for path in sorted((REPOSITORY / "data").glob("*-2026.json")):
        source = (
            path.with_name(f"{CORRECTED}-r2.json") if path.stem == CORRECTED else path
        )
        link(source, work / "repository-r2/data" / path.name)
    # The first run also used the backtest file with the wrong price of November 13, 2026.
    text = (REPOSITORY / "paper/figures/inputs/hindcast-daily-summary.csv").read_bytes()
    old = text.replace(b"2026-11-13,68236.54,", b"2026-11-13,64113.26,")
    old = old.replace(b",29.21844200074074,", b",27.45288035982498,")
    (work / BUNDLE).mkdir(parents=True)
    (work / BUNDLE / "hindcast-daily-summary.csv").write_bytes(old)
    if inputs is None:
        return
    for row in table("inputs.csv"):
        source, target = inputs / row["file"], work / row["file"]
        if not source.exists():
            print("missing", row["file"])
            continue
        data = source.read_bytes()
        if digest(data) != row["sha256"]:
            print("differs from the file we used:", row["file"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        if target.name.endswith("_CSV.zip"):
            shutil.unpack_archive(target, target.parent / f"x_{target.name[:-8]}")
        if target.name == "fed_h15.zip":
            shutil.unpack_archive(target, target.parent / "x_fed_h15")


def price_record(work):
    """Data of round 2 with a high of $2.75 instead of $15.00 on November 25, 2011."""
    place = work / FM / "price-record-2011/round2"
    rows = json.loads((work / FM / "round2/bitstamp.json").read_text())
    rows["2011-11-25"][1] = 2.75
    (place / "bitstamp.json").write_text(json.dumps(rows))
    if not (place / "cm.json").exists():
        link(work.resolve() / FM / "round2/cm.json", place / "cm.json")


def both_runs(work):
    """The audit read both runs on other networks from one file."""
    runs = {
        f"part2 {k}": json.loads((work / HORIZON / f"{k}.json").read_text())
        for k in ("first-run", "amended-run")
    }
    (work / HORIZON / "results.json").write_text(json.dumps(runs))


def keep_first_run(work):
    """The checks read the first output of the networks from its own folder."""
    shutil.copytree(
        work / NEURAL / "out/real", work / NEURAL / "run1", dirs_exist_ok=True
    )


def keep_first_run_5(work):
    """Later programs of round 5 read the first output of the deciding run."""
    source, target = work / NETWORKS_5 / "out/real", work / NETWORKS_5 / "run1"
    target.mkdir(exist_ok=True)
    for name in ("results.json", "forecasts.npz"):
        shutil.copy(source / name, target / name)


def release_dates(work):
    """The audit read the printed schedules as text. This version of the text is a new one."""
    for path in sorted((work / GLOBAL / "data/omb").glob("*.pdf")):
        target = work / AUDIT_4 / f"{path.stem}.txt"
        subprocess.run(["pdftotext", "-raw", str(path), str(target)], check=True)


def final_files(work):
    """The review read two files of the networks that no published program writes as a whole."""
    for name in ("results.json", "failures.json"):
        shutil.copy(HERE / "round-4-neural" / name, work / NEURAL / name)


def drop_copy(path):
    """The deciding run refuses to start if a result exists, even a copied one."""
    if path.exists() and path.stat().st_mtime == 0:
        path.unlink()


def step(work, names):
    if names == ["offline"]:
        names = list(OFFLINE)
    if names == ["networks"]:
        names = list(NETWORKS)
    for name in names:
        folder, arguments, output, extra = STEPS[name]
        if name == "check-price-record-2011":
            price_record(work)
        if name == "check-round-3-audit-corrections":
            both_runs(work)
        if name == "check-round-4-audit-macro":
            release_dates(work)
        if name.startswith("check-round-4-review"):
            final_files(work)
        if name == "round-4-risk":
            drop_copy(work / RISK / "results.json")
        if name == "round-5-value":
            drop_copy(work / VALUE_5 / "decision.json")
        if name == "round-13-strategy":
            drop_copy(work / STRATEGY_13 / "test13.json")
        run = subprocess.run(
            [sys.executable, "-B", *arguments],
            cwd=work / folder,
            env=os.environ | extra,
            capture_output=True,
            check=False,
            text=True,
        )
        (work / folder / (output or f"{name}.out")).write_text(run.stdout)
        print("done" if run.returncode == 0 else "FAILED", name, flush=True)
        if run.returncode:
            print(run.stderr[-1500:])
            return True
        if name == "round-4-networks":
            keep_first_run(work)
        if name == "round-5-networks":
            keep_first_run_5(work)
    return False


def lines(text):
    return [line.rstrip() for line in text.rstrip().splitlines()]


def untimed(line):
    """Without run times, local paths and the way in which numpy prints a number."""
    line = re.sub(r"np\.float64\(([^()]*)\)", r"\1", line)
    line = re.sub(r"(seconds\W+)[\d.e-]+", r"\1", line)
    line = re.sub(r"\S*/(\w+\.py:\d+)", r"\1", line)
    return re.sub(r"\d+(\.\d+)? ?s\b", "", line)


def without_times(value):
    """Results of the networks also hold run times, which differ in every run."""
    if isinstance(value, dict):
        return {k: without_times(v) for k, v in value.items() if "seconds" not in k}
    return [without_times(v) for v in value] if isinstance(value, list) else value


def compare(work):
    """Every published result that has a counterpart in WORK."""
    differ = False
    for row in table("provenance.csv"):
        path = work / row["work_path"].split(";")[0]
        if not row["work_path"] or path.name.endswith(LAID_OUT):
            continue
        published = HERE / row["file"]
        if not path.exists():
            state = "not computed"
        elif path.stat().st_mtime == 0:
            state = "copied, not computed"
        elif path.suffix == ".json":
            new, old = (json.loads(p.read_text()) for p in (path, published))
            state = "identical" if new == old else "DIFFERENT"
            if new != old and without_times(new) == without_times(old):
                state = "identical, except run times"
        else:
            new, old = lines(path.read_text()), lines(published.read_text())
            rest = iter(new)
            state = "identical" if new == old else "DIFFERENT"
            if new != old and all(line in rest for line in old):
                state = "identical, with extra lines"
            if new != old and [*map(untimed, new)] == [*map(untimed, old)]:
                state = "identical, except times, paths or number format"
        differ |= state == "DIFFERENT"
        print(f"{row['file']}: {state}")
    return differ


def start():
    """Run every program without data and without a network connection."""
    bad, lacking = 0, 0
    closed = {f"{k}_proxy": "http://127.0.0.1:9" for k in ("http", "https")}
    with tempfile.TemporaryDirectory() as name:
        work = Path(name) / "work"
        prepare(work)
        programs = [r for r in table("provenance.csv") if r["file"].endswith(".py")]
        for row in programs:
            path = work / row["work_path"].split(";")[0]
            guarded = "__name__" in path.read_text()
            load = f"import importlib; importlib.import_module({path.stem!r})"
            command = ["-c", load] if guarded else [path.name]
            folder = path.parent
            if not guarded and folder.name in ("scripts", "round2"):
                folder, command = folder.parent, [f"{folder.name}/{path.name}"]
            if (
                row["file"] == "round-4-common/fetch.py"
            ):  # it waits minutes before it gives up
                hurry = "import runpy, time; time.sleep = lambda s: None; "
                command = ["-c", f"{hurry}runpy.run_path({path.name!r})"]
            run = subprocess.run(
                [sys.executable, "-B", *command],
                cwd=folder,
                env=os.environ | closed,
                capture_output=True,
                check=False,
                text=True,
                timeout=300,
            )
            last = (run.stderr.strip().splitlines() or [""])[-1]
            good = run.returncode == 0 or any(s in last for s in STOPS)
            needs = next((v for k, v in NEEDS.items() if k in last), None)
            if not good and needs:
                lacking += 1
                print(needs, row["file"], sep=" - ")
                continue
            bad += not good
            reason = "imported" if guarded else last[:70] or "ran"
            print(
                "starts" if good else "BROKEN",
                row["file"],
                "-",
                reason if good else last,
            )
    print(f"{len(programs) - bad - lacking} of {len(programs)} programs start")
    if lacking:
        print(f"{lacking} could not be tried, because a package or tool is missing")
    return bool(bad)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("verify", "start", "list"):
        commands.add_parser(name)
    for name in ("prepare", "step", "compare"):
        commands.add_parser(name).add_argument("work", type=Path)
    commands.choices["prepare"].add_argument("--inputs", type=Path)
    commands.choices["prepare"].add_argument("--results", action="store_true")
    commands.choices["step"].add_argument(
        "names", nargs="+", choices=["offline", "networks", *STEPS]
    )
    a = parser.parse_args()
    if a.command == "verify":
        return verify()
    if a.command == "start":
        return start()
    if a.command == "list":
        for name in STEPS:
            remark = "(network)" if name in NETWORK else ""
            if name in SIMULATION:
                remark = "(needs powsec-cli)"
            print(name, "(needs PyTorch)" if name in NETWORKS else remark)
        return False
    if a.command == "prepare":
        return prepare(a.work, a.inputs, a.results)
    return step(a.work, a.names) if a.command == "step" else compare(a.work)


if __name__ == "__main__":
    sys.exit(main())
