---
title: "PoW Security Models second program for the joint model"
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
# PoW Security Models second program for the joint model

This directory holds a second program for the sixth strategy test. An AI agent based on another model wrote it from a description, before it saw the first program, and then reviewed the code.

## 1. Result

**All values of the joint model agree:** end values, delays, trades, falls, value of the calls and the single years. So do the values for the other coins and for Bitcoin from 2016 to 2019.

**The review found errors in the side tests.** The first program dated the closes of some markets in UTC, so that a few Asian and Pacific closes lay one day too early; it used only every third or seventh shift in three tests; it compared the coin vote with an average instead of run by run; and for 2016 to 2018, it used class values of 2019. We corrected all of this before publication ([AMENDMENTS](../../round-10-strategy/AMENDMENTS.txt)). No conclusion changed.

**98 markets, own networks:** the second program trained networks of its own design. The typical market ends 11% below holding with both warnings, and only 33 of 98 markets do better (p = 0.53). The first program gives 17% below, 26 of 98 and p = 0.32. Both say that the warnings are not general.

**What the review adds:** the two crashes that the alarm avoided were known when the joint model was designed, and the result of the best coin does not prove anything about the whole strategy.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. The program also reads tables that `export10.py` writes; we do not publish prices.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc10.py](recalc10.py) | The program |
| [recalc10.json](recalc10.json) | Its result |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
