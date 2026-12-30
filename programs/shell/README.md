---
title: "PoW Security Models Shell root"
document_type: "readme"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Shell root

This directory is the language root of the module `shell` in PoW Security Models, with the manifest, lockfile, toolchain pin, and tool configuration of its ecosystem (`OD-13`).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [check-deep.sh](check-deep.sh) | Deep validation lane for mutation testing |
| [check-fast.sh](check-fast.sh) | Fast validation lane for every change |
| [check-full.sh](check-full.sh) | Full validation lane before integration and release |
| [issue-forecast.sh](issue-forecast.sh) | Publishes the daily forecast and updates the scores |
| [publish-live-line.sh](publish-live-line.sh) | Checks and publishes only new strategy log and receipt lines |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Scheduled publication

Run `issue-forecast.sh` at 00:20 UTC. It passes `--require-scoring-window` to `forecast.py issue` by default. From the UTC close through 7,200 seconds later, inclusive, issuance is allowed; otherwise it stops with an error before writing a forecast. `--scoring-deadline-seconds SEC` overrides `POWSEC_FORECAST_DEADLINE_SECONDS` (default `7200`). Only an explicit `--allow-outside-scoring-window` skips the guard. Neither option changes which forecasts count under the scoring rules in [forecasts](../../forecasts/README.md).

Run `publish-live-line.sh --live-dir DIR` after each strategy decision. `--live-dir DIR` takes precedence over `POWSEC_LIVE_DIR`. If neither is set, the publisher stops with an error. The publisher validates the log and receipts described in the live strategy [README](../../research/strategy-live/README.md) before appending. It works on a detached copy of `origin/main` and pushes only those two files. A repeated run without new lines makes no commit. The publisher retries a push up to three attempts in total and stops if the remote record changed.
