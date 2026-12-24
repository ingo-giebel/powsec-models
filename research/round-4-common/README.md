---
title: "PoW Security Models forecast research round 4, common part"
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
# PoW Security Models forecast research round 4, common part

This directory holds what the three parts of round 4 share: the common plan, the method rules and the download of prices.

## 1. The question

Can a neural network, another kind of risk model or data on the world economy forecast better than our published models? The common plan fixed the targets, the periods, the opponents, the test and the words of the verdict before any new series was loaded. Each part then wrote its own plan. The plans call the three parts “lanes”: N for the [networks](../round-4-neural/README.md), R for the [risk models](../round-4-risk/README.md) and G for the [economic data](../round-4-global/README.md).

## 2. Method rules

The common plan keeps the eight method rules of round 3 binding. We publish them here for the first time. They were not logged with a hash.

## 3. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Common plan of round 4 |
| [METHOD-RULES.txt](METHOD-RULES.txt) | Method rules of rounds 3 and 4 |
| [HASHES.txt](HASHES.txt) | Log of the common plan and of the three assignments, which are not published |
| [fetch.py](fetch.py) | Download of the Bitstamp prices in steps of five minutes and one hour |
| [fetch-log.txt](fetch-log.txt) | Counts and gaps of these prices |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
