---
title: "PoW Security Models data sources of the forecast research"
document_type: "evidence"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models data sources of the forecast research

This document names the sources of the data behind the forecast tests, says when and how we obtained them, and where comparable data can be found. It completes the machine-readable list [inputs.csv](inputs.csv).

## 1. How we obtained the data

All data are publicly available. We downloaded them on December 23 and 24, 2026 (UTC) through the public interfaces of the providers, without an account or a key. The raw data are not part of this repository. It holds the programs that download them, a description of each file, and results that we computed ourselves. The result files contain a few single prices, where one day decided a result.

## 2. Sources

Table 1 lists the sources. The first comparison and the development of round 1 use only the [data of this repository](../data/README.md).

**Table 1.** Sources. `Files` counts the entries in the list of files, `Retrieved` gives the day in December 2026 (UTC), and `Interface` leads to the page or address of the data.

| Source | What we used | Files | Retrieved | Interface |
|---|---|---:|---|---|
| Coinbase Exchange | Daily prices and volume of Bitcoin and six other coins | 12 | 23 | [Candles](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles) |
| Bitstamp | Daily prices of Bitcoin and six other coins; for rounds 4 and 5, prices of Bitcoin and five other coins by the hour and of Bitcoin by five minutes | 20 | 23 | [OHLC data](https://www.bitstamp.net/api/) |
| Bitfinex | Daily prices of six other coins, as a third reference | 8 | 23 | [Candles](https://docs.bitfinex.com/reference/rest-public-candles) |
| Binance | Prices of 16 other coins by the hour, in the dollar token USDT, only to train the large network of round 5 | 16 | 24 | [Public archive](https://data.binance.vision/), [description](https://github.com/binance/binance-public-data) |
| Coin Metrics | Fees, block counts, mining power, exchange flows, supply and further daily series | 13 | 23 | [Community data](https://docs.coinmetrics.io/access-our-data/api) |
| mempool.space | Difficulty adjustments and one block height | 4 | 23 | [REST](https://mempool.space/docs/api/rest) |
| litecoinspace.org | The same for Litecoin | 2 | 23 | [Site](https://litecoinspace.org/) |
| Deribit | Index of the swings expected by option traders (DVOL) | 2 | 23 | [Documentation](https://docs.deribit.com/) |
| Bybit | Funding rates of two futures contracts | 2 | 23 | [Funding rates](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate) |
| US Treasury | Yields for two and ten years, real yield for ten years, cash balance of the government | 34 | 24 | [Yields](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve), [cash balance](https://fiscaldata.treasury.gov/api-documentation/) |
| Federal Reserve Board | Balance sheet and dates of the interest-rate meetings | 12 | 24 | [Data download](https://www.federalreserve.gov/datadownload/), [meetings](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| Federal Reserve Bank of New York | Reverse repurchase operations | 14 | 24 | [Markets data](https://markets.newyorkfed.org/static/docs/markets-api.html) |
| Office of Management and Budget | Yearly calendar of statistical releases | 16 | 24 | [Address in the program](round-4-global/fetch.py) |
| Office of Financial Research | Financial Stress Index and the list of its revisions | 2 | 24 | [Index](https://www.financialresearch.gov/financial-stress-index/) |
| European Central Bank | Reference rate of the euro in dollars | 1 | 24 | [Data portal](https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A) |

The exact address, period and time step of every request are in the download programs, which `inputs.csv` names for each file. The daily forecasts load their data each day after midnight UTC with [forecast.py](../programs/python/forecast.py), and each published file states when it was made.

We computed changes, averages and signals from the official data, as the [plan of round 4](round-4-global/PLAN.txt) describes.

## 3. Comparable data from other sources

Table 2 says where similar data can be found, for a repetition of our tests with other sources.

**Table 2.** Comparable data. `Data` names the series, `Other source` where similar data can be found, and `Difference` what to expect.

| Data | Other source | Difference |
|---|---|---|
| Prices of Bitcoin and other coins | Coinbase and Bitstamp replace each other; [Kraken](https://support.kraken.com/articles/360047124832-downloadable-historical-ohlcvt-open-high-low-close-volume-trades-data), archive since the start of each market; [Binance](https://github.com/binance/binance-public-data), archive since August 2017; [CryptoDataDownload](https://www.cryptodatadownload.com/data/), files of several exchanges | Daily closing prices of Coinbase and Bitstamp typically differ by 0.04% from July 2016 to 2022 and by 0.01% since 2023, at most by 6.3% (December 12, 2017). Binance quotes most prices in the dollar token USDT. |
| Trading volume | The same exchanges | Every exchange has its own volume. Results for Coinbase need not hold elsewhere. |
| Fees, block counts, difficulty | A Bitcoin node of one's own ([getblockstats](https://bitcoincore.org/en/doc/29.0.0/rpc/blockchain/getblockstats/)); [Blockchain.com](https://www.blockchain.com/explorer/charts), daily charts | The blockchain is the same for everyone. Daily values can differ in the time that assigns a block to a day. |
| Funding rates | [Binance](https://github.com/binance/binance-public-data), archive of its futures | Other contracts and another exchange |
| Swings expected by option traders | We know of no index with the same definition | |
| Economic data | The publishers in Table 1 are the original sources | They revise their series. |

We compared only the prices of Coinbase and Bitstamp ourselves. Our tests on both exchanges are in the [register](REGISTER.md).

## 4. Sources examined for round 4 and left out

The tests of rounds 4 and 5 took their prices only from Bitstamp, so their numbers must not be mixed with those from Coinbase. Table 3 lists sources that it left out for reasons of method or access.

**Table 3.** Sources left out in round 4. `Source` names the data, and `Reason` says why we did not use them.

| Source | Reason |
|---|---|
| Bybit, Bitfinex | Excluded from round 4 by the common plan. |
| Bureau of Labor Statistics, Energy Information Administration | Their servers refused the program (HTTP 403). The release dates come from the printed calendar instead. |
| Daily indices of policy uncertainty and geopolitical risk | Recent values are revised, and the file does not show what was known at the time. |
| Broad dollar index of the Federal Reserve | Old values are calculated again, and it appears weekly. The rate of the euro took its place. |
| Stress index of the European Central Bank (CISS) | It measures much the same as the index we used. One more series would only have added tests. |

## 5. Files

The list [inputs.csv](inputs.csv) holds 161 files. For each it gives the original path, size, SHA-256, provider, first and last day, time of retrieval in UTC and the program that downloads it. Two files are prices after repair, and one is the record of these repairs; the download program writes all three. Four files are copies of earlier ones.

## 6. What differs in a new download

A new download will rarely have the same hash, for these reasons:

- Some programs load data up to the day of the download.
- The Bitstamp file of round 2 contains the unfinished day of December 23, 2026, which no test uses.
- Coin Metrics corrects old values.
- Exchanges correct old prices.
- Official publishers revise their series; the file of the current year grows every business day.
- The files of round 4 with prices are compressed archives; the same prices can give another hash.
