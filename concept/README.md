---
title: "PoW Security Models concept"
document_type: "readme"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models concept

This directory holds the architectural, mathematical, and configuration specifications of PoW Security Models (`OD-06`), governing the `v2.0` Rust simulation engine and the empirical follow-up study.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [CONCEPT](CONCEPT.md) | Coupled five-engine `v2.0` architecture, state equations, empirical motivation, and backtest protocol |
| [SCENARIO-CONTRACT](SCENARIO-CONTRACT.md) | Parameter dictionary, physical units, cross-field invariants, and requirement traceability for `scenario.schema.json` |
