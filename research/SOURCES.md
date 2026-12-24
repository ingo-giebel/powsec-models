---
title: "PoW Security Models data sources of the forecast research"
document_type: "evidence"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models data sources of the forecast research

This document names the providers of the data behind the forecast tests and explains how to obtain the same series. It completes the machine-readable list [inputs.csv](inputs.csv).

## 1. Why the data are not here

The data belong to their providers, and each provider sets its own terms. We therefore publish only the programs that download them, the description of each file and results that we computed ourselves. Whoever downloads the data must follow the terms of the provider. The result files contain a few single prices, where one day decided a result.

## 2. Providers

Table 1 lists the providers. All series were available without an account on December 23, 2026.

**Table 1.** Providers. `Files` counts the entries in the list of files, and `Link` leads to the terms or, where we found none that can be read without an account, to the site.

| Provider | What we used | Files | Link |
|---|---|---:|---|
| Coinbase Exchange | Daily prices and volume of Bitcoin and six other coins | 12 | [Terms](https://www.coinbase.com/legal/market_data) |
| Bitstamp | Daily prices of Bitcoin and six other coins | 13 | [Terms](https://www.bitstamp.net/api/) |
| Bitfinex | Daily prices of six other coins, as a third reference | 8 | [Terms](https://www.bitfinex.com/legal/general/market-data/) |
| Coin Metrics | Fees, block counts, mining power, exchange flows, supply and further daily series | 13 | [Site](https://docs.coinmetrics.io/access-our-data/api) |
| mempool.space | Difficulty adjustments and one block height | 4 | [Terms](https://mempool.space/terms-of-service) |
| litecoinspace.org | The same for Litecoin | 2 | [Site](https://litecoinspace.org/) |
| Deribit | Index of the swings expected by option traders (DVOL) | 2 | [Terms](https://statics.deribit.com/files/TermsofServiceDeribit.pdf) |
| Bybit | Funding rates of two futures contracts | 2 | [Site](https://www.bybit.com/en/) |

The first comparison and the development of round 1 use only the [data of this repository](../data/README.md).

## 3. Files

The list [inputs.csv](inputs.csv) holds 59 files. For each it gives the original path, size, SHA-256, provider, first and last day, time of retrieval in UTC and the program that downloads it. Two files are prices after repair, and one is the record of these repairs; the download program writes all three. Four files are copies of earlier ones.

## 4. What differs in a new download

A new download will rarely have the same hash, for these reasons:

- Some programs load data up to the day of the download.
- The Bitstamp file of round 2 contains the unfinished day of December 23, 2026, which no test uses.
- Coin Metrics corrects old values.
- Exchanges correct old prices.
