---
title: "PoW Security Models live record of the strategies"
document_type: "readme"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models live record of the strategies

This directory holds the setup of a live record: thirteen frozen strategies decide after every US trading day, with play money. Only new prices can show whether the lead of the past was real.

## 1. Rules

- **Start:** $100,000 for each strategy at the close of December 28, 2026. Both pre-trade baseline lines are in the log: eleven strategies for December 23, and all thirteen frozen strategies for December 24 (stored on December 25 at 06:14:41 UTC with six calls for Bitcoin and seven for world shares).
- **Decision:** after each US trading day, every strategy names what it holds next: Bitcoin (`B`), world shares (`M`) or US Treasury bills (`T`).
- **Trade:** at the close of the next US trading day, with the costs of the earlier tests.
- **No second chance:** a decision counts only for that one day, and only if it was stored before the close. Otherwise it is void, and the strategy keeps what it holds.
- **No changes:** models and settings stay as they are. [HASHES.txt](HASHES.txt) lists the hash of every program. In the published copy of `models.py`, one local path is replaced; [provenance.csv](../provenance.csv) gives both hashes.

We will judge the record after one year at the earliest. Most of the strategies trade only 0.5 to 9 times a year, so even a year says little.

## 2. The strategies

Table 1 lists them. The log uses German names.

**Table 1.** Frozen strategies. `Name in the log` is the key in `log.jsonl`, `Strategy` explains it, and `Holds` gives the logged decision for December 24, 2026.

| Name in the log | Strategy | Holds |
|---|---|---|
| Baseline | Average of nine models, chosen on 2016 to 2019 | Bitcoin |
| Alle Daten + Halving-Termine | Boosted trees on all data and the halving | Bitcoin |
| Börsenstress | Market stress and credit | World shares |
| Geplant ohne Kalender | Main model 1 of the second test, without the halving | World shares |
| Geplant mit Kalender | Main model 2 of the second test, with the halving | World shares |
| Gelernter Rhythmus | Rhythm learned from past prices | World shares |
| Rhythmus + Dollar | The same with the dollar | World shares |
| Bäume aus drei Währungen | Boosted trees trained on three coins | Bitcoin |
| Vier Netze gemittelt | Average of four ways to train a network | Bitcoin |
| Netz ohne Nachtraining | Network trained once | Bitcoin |
| Netz mit Nachtraining | Network trained further every month | Bitcoin |
| Rhythmus + Blasennetz | Leading model: rhythm and bubble network | World shares |
| Eine Warnung genügt | Joint model: Bitcoin only if neither the leading model nor market stress warns | World shares |

The last two strategies were added on December 24, 2026, after their results since 2020 were known; [AMENDMENTS.txt](AMENDMENTS.txt) says how. The networks of the leading model keep their weights of January 2026. The file with these weights is not published, because it is binary; [weights10.py](../round-10-strategy/weights10.py) writes it, and [HASHES.txt](HASHES.txt) gives its hash.

The models with the halving assume that the present cycle lasts 1,461 days, until April 20, 2028. For finished cycles they use the true dates, which are known today. The error of the past tests therefore does not exist here.

## 3. What the record can prove, and what not

Each line of the log carries the hash of the line before, and [receipts.jsonl](receipts.jsonl) says when it was stored. These times come from our own computer. The version history of this repository shows when we published a line. We do not publish every day, so between two uploads nobody outside can check the times.

The live record can be reproduced independently from a clean clone of this repository using [reproduce_from_github.py](reproduce_from_github.py). It materializes the `root/` layout expected by `live.py` and `fetch_live.py` directly from the tracked repository modules (including the exact compact `root/round5/strategy/config.json` matching [HASHES.txt](HASHES.txt)), verifies code and config digests against [HASHES.txt](HASHES.txt) and [provenance.csv](../provenance.csv), optionally downloads all public unauthenticated data series and deterministically rebuilds `root/round10/networks.npz`, and runs `live.py --replay <YYYY-MM-DD>`:

```bash
# 1. Materialize root/ in an isolated workspace and verify frozen code digests
python3.14 research/strategy-live/reproduce_from_github.py \
  --workdir /tmp/powsec-live-repro \
  --check-code-hashes

# 2. Download public raw series, rebuild root/round10/networks.npz (requires curl, soffice, PyTorch),
#    and replay a trading day's 13 frozen strategy calls
python3.14 research/strategy-live/reproduce_from_github.py \
  --workdir /tmp/powsec-live-repro \
  --fetch-and-build \
  --replay 2026-12-23
```

Omitting `--workdir` materializes the gitignored `research/strategy-live/root/` workspace inside the clone while keeping `git status` clean. If upstream providers later revise historical macro or price series, a fresh download sees the revised history whereas the hash-chained `log.jsonl` and `receipts.jsonl` preserve the exact point-in-time decisions stored before each US market close.

## 4. Contents

Table 2 maps each entry of this directory to its responsibility.

**Table 2.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [live.py](live.py) | Loads the data, lets the strategies decide and writes the log |
| [fetch_live.py](fetch_live.py) | Refreshes the data |
| [reproduce_from_github.py](reproduce_from_github.py) | Materializes `root/`, verifies digests, optionally fetches public data and rebuilds `networks.npz`, and replays `live.py` from a clean clone |
| [models.py](models.py) | Program of the first test; the last trading day is passed in |
| [lead10.py](lead10.py) | The leading model and the joint rule |
| [rhythm6.py](rhythm6.py) | Program of the second test; the years are open-ended |
| [m7.py](m7.py) | Program of the third test; hourly prices of ether and litecoin are extended |
| [raw.py](raw.py) | Reader of the economic data of round 4; the years are open-ended |
| [log.jsonl](log.jsonl) | The decisions |
| [receipts.jsonl](receipts.jsonl) | Time at which each line was stored |
| [HASHES.txt](HASHES.txt) | Hashes of all programs, as frozen |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Changes before the first trade |
| [test_books.py](test_books.py) | Tests of money, sessions and late decisions |
| [test_books.txt](test_books.txt) | Printed output of `test_books.py` |
| [test_main.py](test_main.py) | Test of a whole run without data |
| [test_main.txt](test_main.txt) | Printed output of `test_main.py` |
| [compare_replay.py](compare_replay.py) | Compares the live program with the earlier tests |
| [compare_replay.txt](compare_replay.txt) | Printed output: days with another decision, because sources had corrected values |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
