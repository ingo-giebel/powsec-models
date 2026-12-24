---
title: "PoW Security Models forecast research"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models forecast research

This content area holds the plans, programs and results behind the forecast claims of the [paper](../paper/README.md) and of the [live forecasts](../forecasts/README.md). It shows what we tested and what failed. The programs are published as they ran, weaknesses included.

## 1. What we tested

There were four stages. The first comparison tried standard models on 2025 and 2026. Round 1 chose own models on 2023 and 2024, missed its first criterion and then tested them on 2016 to 2022. Round 2 asked one question for each part of the network. Round 3 tested the direction of the price, new targets, the horizon, other cryptocurrencies and versions that adapt to calmer years.

Eight forecasts from rounds 1 and 2 passed their main test, and three of these passed every further check. In round 3, two forecasts of trading volume and one of the daily span passed as well. These eleven are published daily. No model predicted the size or the direction of the price change. The [register](REGISTER.md) lists every test up to December 23, 2026 with its result; later checks are not in it yet.

## 2. What you can verify, and what not

**The order of our work rests on our own records.** We did not publish the plans before the runs. According to our log and to file dates, each plan came first; [PLANS](PLANS.md) gives the times and one case in which they are too close to tell. Nobody outside can verify them.

**The years were not new to us.** Every test uses history that everybody knows. We say in each plan what we had already seen. Only the [live forecasts](../forecasts/README.md) avoid this.

**The data are not included.** The prices, fees and block counts belong to their providers. We publish the download programs and, for each file, its source, period, size and hash ([SOURCES](SOURCES.md)). A new download can differ, because providers correct old values.

**The programs have known weaknesses.** We did not repair them after the fact. [KNOWN-ISSUES](KNOWN-ISSUES.md) lists each one with its effect.

## 3. Run it again

Run these commands from the repository root with `uv` installed. The check programs need one package more than the paper, `statsmodels`.

```sh
export UV_PROJECT_ENVIRONMENT="$PWD/scratch/research-venv"
export PYTHONDONTWRITEBYTECODE=1
research() { uv run --project programs/python --locked --with statsmodels==0.15.0 python research/run.py "$@"; }
python3 research/register.py --check
research verify
research start
research prepare scratch/research-work
research list
```

The command `verify` compares every file with its recorded hash. The command `start` shows that every program starts without data. The command `prepare` lays out the original folders, because the programs expect them; with `--inputs DIR` it also copies downloaded data. The command `step` then runs single steps, and `compare` compares the new results with the published ones. The first comparison needs only the data in this repository.

In the night of December 23, 2026, we ran every step again from this published version, on one machine and with the data we had used. All 43 result files agree with the published ones, 41 of them exactly. Two text outputs differ by one line each that is not a result: a message about the data and the current block height. A new download for round 1 and for the adaptive versions gave the same data as before. The downloads for the other parts were not repeated.

## 4. Changes for publication

The file [provenance.csv](provenance.csv) lists every file with the hash of the original, the hash of the published version and the change. Of 113 files, 70 are unchanged to the byte. In 26 result files only the indentation differs; `verify` restores the original bytes and checks their hash. In the other 17 we replaced local paths and three words that named a role or a file, or removed blanks at line ends and one line with a run time.

One program is new: [fetch_bitstamp.py](round-1/fetch_bitstamp.py) replaces a download program that was not kept.

We left out raw data, working notes, drafts of reports, test runs on artificial data, drawings and files that a published program can write again.

## 5. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [REGISTER](REGISTER.md) | Every forecast test with its result, written by a program |
| [PLANS](PLANS.md) | The plans, their hashes and times, and what changed for publication |
| [KNOWN-ISSUES](KNOWN-ISSUES.md) | Known weaknesses of plans and programs and their effect |
| [SOURCES](SOURCES.md) | Providers of the data, and what we used from them |
| [first-comparison](first-comparison/README.md) | Standard models against simple rules on 2025 and 2026 |
| [round-1](round-1/README.md) | Own models: choice on 2023 and 2024, test on 2016 to 2022 |
| [round-2](round-2/README.md) | One model for each part of the network, tested on 2019 to 2026 |
| [round-3-direction](round-3-direction/README.md) | Direction of the price and five new targets |
| [round-3-horizon](round-3-horizon/README.md) | Reach of the forecasts, and the same models on six other cryptocurrencies |
| [round-3-adaptive](round-3-adaptive/README.md) | Versions that adapt to calmer years |
| [checks](checks/README.md) | Second programs, stress tests and an audit |
| [register.json](register.json) | The register with all fields |
| [register.py](register.py) | Program that writes the register from the result files |
| [run.py](run.py) | Checks the published files and runs the programs again |
| [provenance.csv](provenance.csv) | Origin, hashes and changes of every file |
| [inputs.csv](inputs.csv) | Source, period, size and hash of every data file we used |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
