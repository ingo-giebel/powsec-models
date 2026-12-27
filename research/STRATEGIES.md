---
title: "PoW Security Models overview of all strategies"
document_type: "evidence"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models overview of all strategies

This document lists every strategy of our first three tests on December 24, 2026, including every failure. The [fourth test](round-8-strategy/README.md) compares daily calls with chance and with crude rules and adds combined networks. The program [strategies.py](strategies.py) writes it from the result files; nobody edits it by hand.

## 1. How to read it

A strategy starts with $100,000 on January 2, 2020. A model forecasts the return of Bitcoin and of world shares over the next 30 days. The strategy holds whichever is forecast to do clearly better, and US Treasury bills if both are forecast to fall. It trades one trading day after the forecast. A purchase or sale costs 0.20% for Bitcoin, 0.05% for the share fund and 0.02% for Treasury bills. Taxes are left out. All values are in thousands of dollars on December 23, 2026.

**These numbers describe the past and prove no skill.** Every year was known to us when we built the models, and we tried many. Most of the lead over holding comes from two falls, in 2022 and since autumn 2025. The end values are also rough: rounding one input differently, in the 15th digit, moved one of them from 2,280 to 2,750.

**Models marked † knew too much.** They used the date of the next halving, which nobody knew at the time. Section 2 gives corrected values for the most important ones; the others are shown as they were calculated.

The column `Later trades` gives the average end value if every trade comes 0 to 5 trading days later. A model whose lead shrinks there depended on the exact day.

## 2. Holding, and the corrected models

Holding Bitcoin was the best simple choice: $100,000 became $679,308. Table 1 shows what holding other assets would have given.

**Table 1.** Holding without trading. `Asset` names what is held, `End value` is in thousands of dollars, and `Largest fall` is the deepest drop from an earlier high.

| Asset | End value | Largest fall |
|---|---:|---:|
| Bitcoin | 679 | −77% |
| Half Bitcoin, half world shares | 451 | −69% |
| Nasdaq 100 | 326 | −35% |
| S&P 500 | 249 | −34% |
| Gold | 230 | −35% |
| World shares (MSCI World) | 222 | −34% |
| World shares with emerging markets | 212 | −34% |
| US Treasury bills | 121 | under 1% |

A model of the halving cycle needs the length of the present cycle. Table 2 compares three ways to do without the date that nobody knew. We count the first one, because it is the simplest. In each case, another setting than ours would have won on 2016 to 2019; the last row shows what choosing again would have given.

**Table 2.** Corrected models. `As run` contains the error, `1,461 days` takes four years for every cycle, `Known cycles` uses the true length of finished cycles only, and `Blocks` estimates the rest of a cycle from the missing blocks. End values are in thousands of dollars.

| Model | As run | 1,461 days | Known cycles | Blocks |
|---|---:|---:|---:|---:|
| Baseline: average of nine models | 2,280 | **1,896** | 2,145 | 2,134 |
| Boosted trees on all data, mean of nine runs | 4,033 | **3,829** | 3,709 | 4,340 |
| Time since the halving only, mean of nine runs | 3,600 | **3,161** | 4,266 | 4,092 |
| Main model 2 of the second test, mean of nine runs | 1,359 | **1,039** | 1,359 | 1,105 |
| First test, setting chosen again on 2016 to 2019 | 2,280 | **2,561** | 3,242 | 1,561 |

## 3. First test: prices and the halving

Eleven kinds of model with 21 settings each were compared on 2016 to 2019. The best of these 231 was then run from 2020 on. Table 3 shows it, the best setting of each kind, and a version that chooses again each January. Table 2 has the corrected value of the first row.

**Table 3.** First test. `Model` says what decides, `End value` is in thousands of dollars as calculated, then come the deepest drop from an earlier high and the number of switches.

| Model | End value | Largest fall | Trades |
|---|---:|---:|---:|
| Average of the nine models below: chosen on 2016 to 2019 (baseline) † | 2,280 | −58% | 16 |
| Boosted trees on all inputs † | 4,669 | −53% | 31 |
| Setting chosen again each January by past money † | 4,186 | −53% | 6 |
| Random forest on all inputs † | 3,964 | −53% | 13 |
| Linear regression on all inputs † | 2,107 | −59% | 9 |
| Average past return | 679 | −77% | 0 |
| Distance from the long-term price trend | 679 | −77% | 0 |
| Small neural network on all inputs † | 679 | −77% | 0 |
| Price against its 200-day average | 631 | −68% | 20 |
| Returns of the last one, three and twelve months | 576 | −78% | 5 |
| Time since the last halving † | 430 | −77% | 1 |
| Our published forecasts of swings and falls | 300 | −81% | 8 |

Three models never left Bitcoin. A stricter reading of our rule, a lead of 50 percentage points within 30 days, triggers almost no trade; no model beat holding Bitcoin with it.

## 4. Second test: economic data

The plan named 26 models and two main models among them. Both main models earned more than holding Bitcoin, but no more than chance could explain. Table 4 shows all 26.

**Table 4.** Second test, planned models. `Model` says what decides; the two end values are in thousands of dollars, then come the deepest drop from an earlier high and the number of switches.

| Model | End value | Later trades | Largest fall | Trades |
|---|---:|---:|---:|---:|
| Time since the last halving † | 3,600 | 3,563 | −53% | 3 |
| First test with economic data: linear regression † | 3,564 | 2,704 | −41% | 118 |
| Market stress and credit | 2,221 | 1,608 | −53% | 59 |
| Trained directly on money, all inputs † | 2,067 | 1,189 | −49% | 54 |
| First test with economic data: random forest † | 2,043 | 2,051 | −55% | 85 |
| Boosted trees on all inputs † | 1,892 | 2,590 | −51% | 66 |
| First test with economic data: average † | 1,785 | 1,910 | −53% | 26 |
| Trained directly on money, without the halving | 1,556 | 901 | −60% | 62 |
| First test with economic data: boosted trees † | 1,526 | 1,484 | −49% | 124 |
| Random forest on all inputs † | 1,467 | 1,734 | −62% | 28 |
| First test with economic data: neural network † | 1,413 | 1,067 | −66% | 40 |
| Weighted vote of all models † | 1,213 | 1,050 | −58% | 21 |
| Main model 1: average of all groups without the halving | 1,143 | 807 | −63% | 7 |
| Main model 2: average of all groups † | 1,110 | 1,069 | −61% | 9 |
| Interest rates and the dollar | 1,068 | 1,444 | −56% | 45 |
| Average of money, rates, stress and growth | 1,065 | 912 | −61% | 13 |
| Money: central banks, money supply, stablecoins | 953 | 1,126 | −69% | 18 |
| Attention: Wikipedia, fear and greed, funding rates | 944 | 904 | −63% | 12 |
| All inputs with the sign expected in the plan | 913 | 810 | −59% | 47 |
| Weighted vote of the models without the halving | 884 | 889 | −63% | 21 |
| Bitcoin network data | 857 | 768 | −61% | 38 |
| Boosted trees without the halving | 768 | 854 | −62% | 114 |
| Growth: copper, small and foreign shares, banks, chips | 735 | 719 | −64% | 59 |
| Bitcoin's own price | 695 | 679 | −70% | 15 |
| Bitcoin while it is above its 200-day average | 565 | 846 | −71% | 76 |
| Random forest without the halving | 440 | 446 | −63% | 71 |

Table 5 shows 16 more models. We thought of them after seeing Table 4, so they prove less.

**Table 5.** Second test, models added after the results. Columns as in Table 4.

| Model | End value | Later trades | Largest fall | Trades |
|---|---:|---:|---:|---:|
| Boosted trees on all inputs, mean of nine runs † | 4,033 | 4,063 | −52% | 36 |
| Majority of stress, halving and linear regression † | 3,867 | 2,731 | −38% | 59 |
| One alarm is enough: stress or halving † | 3,804 | 2,870 | −36% | 27 |
| First test with economic data: linear regression, mean of nine runs † | 3,679 | 2,598 | −44% | 112 |
| Time since the last halving, mean of nine runs † | 3,600 | 3,563 | −53% | 3 |
| Market stress and credit, mean of nine runs | 2,582 | 1,610 | −53% | 59 |
| Trained directly on money, all inputs, mean of nine runs † | 1,873 | 1,413 | −49% | 47 |
| First test with economic data: linear regression, decided weekly † | 1,796 | 2,508 | −56% | 51 |
| Main model 2: average of all groups, mean of nine runs † | 1,359 | 1,233 | −61% | 7 |
| Main model 2, size corrected by its own record † | 1,239 | 1,012 | −56% | 9 |
| Market stress and credit, decided weekly | 1,147 | 1,126 | −59% | 19 |
| Main model 1: average of all groups without the halving, mean of nine runs | 1,013 | 750 | −63% | 7 |
| Main model 1, size corrected by its own record | 1,007 | 826 | −67% | 11 |
| Trained directly on money, without the halving, mean of nine runs | 941 | 876 | −66% | 77 |
| Economy, size corrected by its own record | 896 | 848 | −64% | 15 |
| One alarm is enough: economy or Bitcoin's own data | 586 | 699 | −74% | 23 |

Not in the tables is the learned rhythm of this round: a period of about four years, found only in past prices each January. It ended at 2,698 and does not contain the error marked †.

## 5. Third test: more indicators, networks and other coins

The same models were run on three coins. Holding ether gave 1,217, holding litecoin 108. Both main models beat holding Bitcoin and holding litecoin; on ether, only the first one did. For main model 1 (`RELIABLE`), the plan wrote the same sign in all four equal parts of the past, whereas `run7.py` set `need=3` (accepting an input without an estimate in one of the four parts if the remaining three share the same sign; the strict 4-of-4 variant was not run). Table 6 shows all planned models.

**Table 6.** Third test, planned models. `Model` says what decides, the two end values for Bitcoin are in thousands of dollars, and the last three columns divide the end value by that of holding the coin. An empty field means that the model was not run there or that the value was not calculated.

| Model | End value | Later trades | Bitcoin | Ether | Litecoin |
|---|---:|---:|---:|---:|---:|
| Average of main model 1, main model 2 and rhythm | 3,643 | 2,450 | 5.4 | 0.4 | 3.5 |
| Boosted trees with the learned rhythm of Bitcoin |  |  |  | 4.4 | 0.8 |
| Learned rhythm: period of about four years, found in the coin's past prices | 2,717 | 2,767 | 4.0 | 1.6 | 2.6 |
| The same network, never trained again | 2,544 | 1,280 | 3.7 | 0.3 | 11.1 |
| Learned rhythm of Bitcoin, used for the coin |  |  |  | 3.3 | 3.6 |
| Market stress and credit | 2,221 | 1,608 | 3.3 | 1.0 | 4.4 |
| Trained further on times with a similar economy | 1,925 | 1,008 | 2.8 | 1.6 | 4.5 |
| Main model 1: inputs with the same sign across available parts of the past (at least 3 of 4) | 1,869 | 1,599 | 2.8 | 1.1 | 3.3 |
| Trained anew each January | 1,813 | 1,294 | 2.7 | 2.1 | 2.4 |
| Carry trade: yen, yield gap, currencies | 1,721 | 1,223 | 2.5 | 1.5 | 1.4 |
| Larger network, trained further | 1,490 | 1,026 | 2.2 | 0.4 | 1.3 |
| Artificial intelligence: chip and software shares, Wikipedia | 1,378 | 1,300 | 2.0 | 0.7 | 4.2 |
| Average of eleven groups of economic data | 1,325 | 955 | 2.0 | 1.3 | 2.5 |
| Main model 2: network, then trained further by fixed rules | 1,307 | 1,039 | 1.9 | 0.3 | 2.3 |
| Smaller network, trained further | 1,218 | 915 | 1.8 | 1.2 | 5.3 |
| Boosted trees without rhythm | 1,199 | 957 | 1.8 | 1.3 | 1.0 |
| Interest rates and the dollar | 1,068 | 1,444 | 1.6 | 0.6 | 1.4 |
| Money: central banks, money supply, stablecoins | 953 | 1,126 | 1.4 | 2.7 | 2.8 |
| Attention: Wikipedia, fear and greed, funding rates | 944 | 904 | 1.4 | 1.0 | 1.9 |
| Boosted trees with the coin's learned rhythm | 886 | 968 | 1.3 | 2.1 | 1.3 |
| One network for three coins, trained further | 858 | 671 | 1.3 | 2.4 | 3.7 |
| Average of six groups of data on the coin | 811 | 745 | 1.2 | 0.6 | 0.8 |
| Average of the two averages | 808 | 811 | 1.2 | 1.4 | 1.6 |
| Bitcoin network data | 804 | 748 | 1.2 | 0.5 | 1.6 |
| Growth: copper, small and foreign shares, banks, chips | 735 | 719 | 1.1 | 1.4 | 2.2 |
| Recurrent network, trained further | 730 | 560 | 1.1 | 0.1 | 1.0 |
| Shares of crypto companies | 694 | 606 | 1.0 | 0.3 | 1.0 |
| The coin's own price | 692 | 684 | 1.0 | 1.5 | 0.4 |
| Energy prices and mining income | 689 | 507 | 1.0 | 1.0 | 0.7 |
| Ether and litecoin against Bitcoin | 679 | 679 | 1.0 | 1.0 | 1.4 |
| Network trained directly on money | 564 |  | 0.8 | 0.3 | 1.3 |
| Labor market | 551 | 540 | 0.8 | 1.4 | 5.7 |
| Political and market uncertainty | 542 | 787 | 0.8 | 0.4 | 7.0 |
| Share prices against interest rates | 492 | 417 | 0.7 | 2.1 | 0.9 |
| Security worries: thefts, quantum computers, Tether | 282 | 278 | 0.4 | 0.2 | 0.3 |
| Distribution of wealth | 208 | 154 | 0.3 | 0.9 | 0.6 |

Table 7 shows eight models that we thought of after seeing Table 6.

**Table 7.** Third test, models added after the results. Columns as in Table 6.

| Model | End value | Later trades | Bitcoin | Ether | Litecoin |
|---|---:|---:|---:|---:|---:|
| Average of the first four ways of training | 3,140 | 2,559 | 4.6 | 0.7 | 3.2 |
| Learned rhythm of Bitcoin and dollar | 2,940 | 2,821 | 4.3 | 3.2 | 5.0 |
| One alarm is enough: rhythm or dollar | 2,386 | 3,100 | 3.5 | 3.8 | 1.7 |
| Inputs with the same sign on all coins | 2,353 | 1,661 | 3.5 | 0.8 | 2.5 |
| Learned rhythm of Bitcoin and four networks | 2,333 | 1,804 | 3.4 | 0.8 | 3.5 |
| Learned rhythm of Bitcoin and inputs reliable on all coins | 2,321 | 2,142 | 3.4 | 3.1 | 3.2 |
| Dollar, US yield and yield gap to Japan | 1,868 | 2,364 | 2.8 | 3.6 | 1.2 |
| Boosted trees trained on three coins, with the rhythm | 1,709 | 2,028 | 2.5 | 5.2 | 5.2 |

Three of these rules were then tried on more coins. Table 8 shows the result. All coins fell in the same two periods, so this is not independent evidence.

**Table 8.** Further coins. Each field gives the end value divided by that of holding the coin, without delay and as the geometric mean over trades 0 to 5 days later.

| Coin | Learned rhythm of Bitcoin | Rhythm and dollar | Trees trained on three coins |
|---|---:|---:|---:|
| XRP, own data | 4.5 / 3.1 | 2.9 / 3.4 | 2.8 / 3.6 |
| Bitcoin Cash, positions of Bitcoin | 9.1 / 9.2 | 11.0 / 11.0 | 3.2 / 3.1 |
| Stellar since May 28, 2020, positions of Bitcoin | 11.1 / 11.7 | 6.6 / 4.8 | 3.3 / 3.8 |
