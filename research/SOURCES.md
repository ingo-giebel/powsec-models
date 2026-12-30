---
title: "PoW Security Models data sources of the forecast research"
document_type: "evidence"
status: "current"
version: "0.10.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models data sources of the forecast research

This document names the sources of the data behind the forecast tests, says when and how we obtained them, and where comparable data can be found. It completes the machine-readable list [inputs.csv](inputs.csv).

## 1. How we obtained the data

All data are publicly available. We downloaded them on December 23, 24, and 25, 2026 (UTC) through the public interfaces of the providers, without an account or a key. The raw data are not part of this repository, except the 27 observation files of Round 14 (section 5). It holds the programs that download them, a description of each file, and results that we computed ourselves. The result files contain a few single prices, where one day decided a result.

## 2. Sources

Table 1 lists the sources. The first comparison and the development of round 1 use only the [data of this repository](../data/README.md).

**Table 1.** Sources. `Files` counts the entries in the list of files, `Retrieved` gives the day in December 2026 (UTC), and `Interface` leads to the page or address of the data.

| Source | What we used | Files | Retrieved | Interface |
|---|---|---:|---|---|
| Coinbase Exchange | Daily prices and volume of Bitcoin and six other coins; December 6–24, 2026 daily BTC-USD candles (Round 14 holdout) | 13 | 23, 25 | [Candles](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles) |
| Bitstamp | Daily prices of Bitcoin and six other coins; for rounds 4 and 5 and the strategy tests, prices of Bitcoin and five other coins by the hour and of Bitcoin by five minutes; December 6–24, 2026 daily OHLC cross-check (Round 14 holdout) | 22 | 23, 24, 25 | [OHLC data](https://www.bitstamp.net/api/) |
| Bitfinex | Daily prices of six other coins, as a third reference; borrowed positions in Bitcoin | 9 | 23, 24 | [Candles](https://docs.bitfinex.com/reference/rest-public-candles) |
| Binance | Prices of 16 other coins by the hour, in the dollar token USDT, only to train the large network of round 5; funding rate of its Bitcoin future; daily prices of all 803 pairs with USDT, also delisted ones; open positions in futures | 26 | 24 | [Public archive](https://data.binance.vision/), [description](https://github.com/binance/binance-public-data) |
| Coin Metrics | Fees, block counts, mining power, exchange flows, supply and further daily series | 16 | 23, 24 | [Community data](https://docs.coinmetrics.io/access-our-data/api) |
| mempool.space | Difficulty adjustments and one block height; December 6–24, 2026 UTC day-end height snapshots, hashrate/difficulty series, and retarget block `979,776` boundary headers (Round 14 holdout) | 25 | 23, 25 | [REST](https://mempool.space/docs/api/rest) |
| Farside Investors | Round 14 holdout: daily net flows across 12 US spot Bitcoin ETFs (`US$ millions`, `2026-12-07..2026-12-24`, 14 NYSE sessions) | 1 | 25 | [Bitcoin ETF Flow](https://farside.co.uk/btc/) |
| Blockchair | Round 14 holdout: daily Bitcoin block TSV dumps (`2026-12-10`, `2026-12-14`, `2026-12-20`) cross-checking UTC day-end heights | 3 | 25 | [Database dumps](https://gz.blockchair.com/bitcoin/blocks/) |
| litecoinspace.org | The same for Litecoin | 2 | 23 | [Site](https://litecoinspace.org/) |
| Deribit | Index of the swings expected by option traders (DVOL) | 3 | 23, 24 | [Documentation](https://docs.deribit.com/) |
| Bybit | Funding rates of two futures contracts | 2 | 23 | [Funding rates](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate) |
| US Treasury | Yields for two and ten years, real yield for ten years, cash balance of the government | 34 | 24 | [Yields](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve), [cash balance](https://fiscaldata.treasury.gov/api-documentation/) |
| Federal Reserve Board | Balance sheet and dates of the interest-rate meetings; money supply M2; distribution of household wealth; H.15 selected interest rates (strategy test 9) | 15 | 24, 25 | [Data download](https://www.federalreserve.gov/datadownload/), [meetings](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) |
| Federal Reserve Bank of New York | Reverse repurchase operations | 14 | 24 | [Markets data](https://markets.newyorkfed.org/static/docs/markets-api.html) |
| Federal Reserve Bank of St. Louis (FRED) | Strategy test 9: Moody's Seasoned Aaa and Baa corporate bond yields (`AAA`, `BAA`, `DAAA`, `DBAA`) | 4 | 25 | [FRED](https://fred.stlouisfed.org/) |
| Federal Reserve Bank of Chicago | Strategy test 9: National Financial Conditions Index (`NFCI`, sensitivity check) | 1 | 25 | [NFCI](https://www.chicagofed.org/research/data/nfci/current-data) |
| Office of Management and Budget | Yearly calendar of statistical releases | 16 | 24 | [Address in the program](round-4-global/fetch.py) |
| Office of Financial Research | Financial Stress Index and the list of its revisions | 2 | 24 | [Index](https://www.financialresearch.gov/financial-stress-index/) |
| European Central Bank | Reference rate of the euro in dollars; money supply M3 of the euro area; balance sheet of the euro system | 3 | 24 | [Data portal](https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A) |
| Yahoo Finance | Strategy tests: daily prices of funds, shares, currencies, raw materials and volatility indices; funds with dividends; 98 markets for the bubble network; MSCI World since 1972; 15 single-country equity indices and four Treasury yield series (strategy test 9) | 161 | 24, 25 | [Charts](https://finance.yahoo.com/) |
| Kenneth R. French, Dartmouth College | Strategy tests 8 and 9: daily returns of 49 US industries, the US market and five regions | 14 | 24 | [Data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) |
| Wikimedia | Strategy tests: daily views of nine English Wikipedia articles | 9 | 24 | [Pageviews](https://wikimedia.org/api/rest_v1/) |
| DefiLlama | Strategy tests: supply of dollar tokens; list of thefts | 2 | 24 | [Stablecoins](https://defillama.com/stablecoins), [hacks](https://defillama.com/hacks) |
| Alternative.me | Strategy tests: Fear and Greed Index | 1 | 24 | [Index](https://alternative.me/crypto/fear-and-greed-index/) |
| Bureau of Labor Statistics | Strategy tests: unemployment rate, payrolls, temporary jobs, electricity price | 2 | 24 | [Public data interface](https://www.bls.gov/developers/) |
| Ministry of Finance Japan | Strategy tests: yields of Japanese government bonds | 2 | 24 | [Interest rates](https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/) |
| Commodity Futures Trading Commission | Strategy tests: positions in yen futures | 1 | 24 | [Public reporting](https://publicreporting.cftc.gov/) |
| Shiller | Strategy tests: yield of US shares above that of bonds, from long-run earnings; monthly S&P 500 earnings, price, CPI and long rate CSV mirror (strategy test 9) | 2 | 24, 25 | [Online data](https://shillerdata.com/) |
| Economic Policy Uncertainty | Strategy tests: daily index for the United States | 1 | 24 | [Index](https://www.policyuncertainty.com/) |
| Caldara and Iacoviello | Strategy tests: daily index of geopolitical risk | 1 | 24 | [Index](https://www.matteoiacoviello.com/gpr.htm) |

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

For the strategy tests, prices of funds and shares are also available from [Stooq](https://stooq.com/) and from the stock exchanges, currency rates from central banks. Prices with dividends can differ a little between providers.

We compared only the prices of Coinbase and Bitstamp ourselves, and the world share fund with the official yearly returns of its index. Our tests on both exchanges are in the [register](REGISTER.md).

## 4. Sources examined and left out

The tests of rounds 4 and 5 took their prices only from Bitstamp, so their numbers must not be mixed with those from Coinbase. Table 3 lists sources that it left out for reasons of method or access.

In the strategy tests, three kinds of data are missing because the servers refused the download: the volume of news (GDELT), weekly claims for unemployment benefits and the balance sheet of the Bank of Japan (both from FRED). Some indices that round 4 left out for reasons of method are used there, with their present values; [KNOWN-ISSUES](KNOWN-ISSUES.md), entry 84, says what that means.

**Table 3.** Sources left out in round 4. `Source` names the data, and `Reason` says why we did not use them.

| Source | Reason |
|---|---|
| Bybit, Bitfinex | Excluded from round 4 by the common plan. |
| Bureau of Labor Statistics, Energy Information Administration | Their servers refused the program (HTTP 403). The release dates come from the printed calendar instead. |
| Daily indices of policy uncertainty and geopolitical risk | Recent values are revised, and the file does not show what was known at the time. |
| Broad dollar index of the Federal Reserve | Old values are calculated again, and it appears weekly. The rate of the euro took its place. |
| Stress index of the European Central Bank (CISS) | It measures much the same as the index we used. One more series would only have added tests. |

## 5. Files

The list [inputs.csv](inputs.csv) holds 383 files for Rounds 1–13. For each it gives the original path, size, SHA-256, provider, first and last day, time of retrieval in UTC and the program that downloads it. In addition, the 27 compact December 6–24, 2026 public observation files (`224 KB` total) used by Round 14 are archived directly under [round-14-simrepair/observations](round-14-simrepair/observations/) with exact URLs and SHA-256 digests in `sources.json` and [provenance.csv](provenance.csv). Two files in `inputs.csv` are prices after repair, and one is the record of these repairs; the download program writes all three. Twelve files are copies of earlier ones (four within earlier rounds and eight copied from strategy test 8 into strategy test 9). Two tables of the strategy tests are Excel files that we converted from an older format.

## 6. What differs in a new download

A new download will rarely have the same hash, for these reasons:

- Some programs load data up to the day of the download.
- The Bitstamp file of round 2 contains the unfinished day of December 23, 2026, which no test uses.
- Coin Metrics corrects old values.
- Exchanges correct old prices.
- Official publishers revise their series; the file of the current year grows every business day.
- Yahoo Finance adjusts historical ETF closes for dividends and splits. In a one-year comparison, earlier `close` values shifted by about 1.2% for world shares and 3.7% for bills. Do not divide closes from different downloads: `money` uses prices adjusted together and remains the exact total-return account after costs.
- The files of round 4 with prices are compressed archives; the same prices can give another hash.
