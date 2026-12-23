---
title: "PoW Security Models Shell root"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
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
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
