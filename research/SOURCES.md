---
title: "PoW Security Models data sources of the forecast research"
document_type: "evidence"
status: "current"
version: "0.2.0"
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

Table 1 lists the providers. All series were available without an account on December 23 and 24, 2026.

**Table 1.** Providers. `Files` counts the entries in the list of files, and `Link` leads to the terms or, where we found none that can be read without an account, to the site.

| Provider | What we used | Files | Link |
|---|---|---:|---|
| Coinbase Exchange | Daily prices and volume of Bitcoin and six other coins | 12 | [Terms](https://www.coinbase.com/legal/market_data) |
| Bitstamp | Daily prices of Bitcoin and six other coins; for round 4, prices of Bitcoin and five other coins by the hour and of Bitcoin by five minutes | 20 | [Terms](https://www.bitstamp.net/api/) |
| Bitfinex | Daily prices of six other coins, as a third reference | 8 | [Terms](https://www.bitfinex.com/legal/general/market-data/) |
| Coin Metrics | Fees, block counts, mining power, exchange flows, supply and further daily series | 13 | [Site](https://docs.coinmetrics.io/access-our-data/api) |
| mempool.space | Difficulty adjustments and one block height | 4 | [Terms](https://mempool.space/terms-of-service) |
| litecoinspace.org | The same for Litecoin | 2 | [Site](https://litecoinspace.org/) |
| Deribit | Index of the swings expected by option traders (DVOL) | 2 | [Terms](https://statics.deribit.com/files/TermsofServiceDeribit.pdf) |
| Bybit | Funding rates of two futures contracts | 2 | [Site](https://www.bybit.com/en/) |
| US Treasury | Yields for two and ten years, real yield for ten years, cash balance of the government | 34 | [Terms](https://fiscaldata.treasury.gov/api-documentation/) |
| Federal Reserve Board | Balance sheet and dates of the interest-rate meetings | 12 | [Terms](https://www.federalreserve.gov/disclaimer.htm) |
| Federal Reserve Bank of New York | Reverse repurchase operations | 14 | [Terms](https://www.newyorkfed.org/privacy/termsofuse) |
| Office of Management and Budget | Yearly calendar of statistical releases | 16 | [Terms](https://www.whitehouse.gov/copyright/) |
| Office of Financial Research | Financial Stress Index and the list of its revisions | 2 | [Terms](https://www.financialresearch.gov/legal-notices/) |
| European Central Bank | Reference rate of the euro in dollars | 1 | [Terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html) |

The first comparison and the development of round 1 use only the [data of this repository](../data/README.md).

Round 4 took prices only from Bitstamp. Its terms ask companies with commercial purposes to sign an agreement; this work is non-commercial research.

## 3. Terms quoted in round 4

The plan of round 4 quotes the terms that we relied on. Table 2 repeats these sentences as read on December 24, 2026.

**Table 2.** Terms of the sources of round 4. `Source` names the publisher, and `Sentence` quotes its terms as the plan does.

| Source | Sentence |
|---|---|
| Bitstamp | “Bitstamp allows the incorporation and redistribution of our exchange data ... This includes the right to create ratios, calculations, new original works, statistics” |
| Office of Financial Research | “No copyright may be claimed for any work on this website that was created by a federal employee in the course of his or her duties. However, credit is requested” |
| US Treasury, yields | No sentence to quote: work of the US government, and we found no restriction on the pages for policies, privacy and legal notices |
| US Treasury, cash balance | “The data is offered free, without restriction, and available to copy, adapt, redistribute, or otherwise use for non-commercial or commercial purposes.” |
| European Central Bank | “users of this website may make free use of the information obtained directly from it”, if the bank is cited and changes are stated |
| Federal Reserve Board | “information on Board's website is in the public domain and may be copied and distributed without permission” |
| Federal Reserve Bank of New York | “You may: Access the Content, manually or through an automated process ... Modify and create derivative works from the Content.” |
| Office of Management and Budget | “government-produced materials appearing on this site are not copyright protected” |

Our changes to these data: we computed changes, averages and signals from them, as the [plan](round-4-global/PLAN.txt) describes. None of these sources endorses our work.

## 4. Sources that we did not use

Table 3 lists the sources that round 4 looked at and left out.

**Table 3.** Sources left out in round 4. `Source` names the data, and `Reason` says why we did not use them.

| Source | Reason |
|---|---|
| FRED and ALFRED, databases of the Federal Reserve Bank of St. Louis | Their terms forbid use for training a system or for machine learning. |
| Coinbase, Deribit | Coinbase forbids developing and testing models with its data, Deribit forbids publishing derived data. Both were excluded from round 4. |
| Bybit, Bitfinex | Excluded from round 4 by the common plan. |
| Bureau of Labor Statistics, Energy Information Administration | Their servers refused the program (HTTP 403). We did not work around this. The release dates come from the printed calendar instead. |
| Volatility index of Cboe | We could not read the terms. |
| Daily indices of policy uncertainty and geopolitical risk | Recent values are revised, and the file does not show what was known at the time. |
| Broad dollar index of the Federal Reserve | Old values are calculated again, and it appears weekly. The rate of the euro took its place. |
| Stress index of the European Central Bank (CISS) | It measures much the same as the index we used. One more series would only have added tests. |

## 5. Files

The list [inputs.csv](inputs.csv) holds 145 files. For each it gives the original path, size, SHA-256, provider, first and last day, time of retrieval in UTC and the program that downloads it. Two files are prices after repair, and one is the record of these repairs; the download program writes all three. Four files are copies of earlier ones.

## 6. What differs in a new download

A new download will rarely have the same hash, for these reasons:

- Some programs load data up to the day of the download.
- The Bitstamp file of round 2 contains the unfinished day of December 23, 2026, which no test uses.
- Coin Metrics corrects old values.
- Exchanges correct old prices.
- Official publishers revise their series; the file of the current year grows every business day.
- The files of round 4 with prices are compressed archives; the same prices can give another hash.
