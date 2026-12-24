---
title: "PoW Security Models plans of the forecast tests"
document_type: "evidence"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models plans of the forecast tests

This document lists the plans of the forecast tests with their hashes and times, so that a reader can see what we fixed before each run and what we changed later. The plans are stored as text files, because this keeps their original bytes.

## 1. What the times prove

**They prove nothing to an outsider.** The times come from our own log and, where the plan was not logged, from the date of the file. We did not publish the plans before the runs, and no third party holds a copy. You can check that the published text has the hash in our log. You cannot check that the log was written at that time. The daily forecasts are different: the public version history shows when each one appeared.

**For two plans even our own log is silent.** The plans of the first comparison and of the development of round 1 were not logged. In round 1, plan and program carry the same file date, ten seconds before the result. The file dates therefore do not show that the plan came before the program.

**In round 2, the program was finished after the download.** The plan was logged at 20:00:46. The data arrived by 20:00:54, and the program was last saved at 20:00:58.

**In round 4, the plans were logged seconds before the data.** The first economic file arrived one second after the first version of that plan was logged, the prepared prices of the networks 44 seconds after theirs. All programs that decided were logged before their run. One program of the networks was changed in between: it now drops an unfinished day.

**In round 5, all prices but those of the 16 extra coins had been used before.** The plan of the networks was logged a few seconds before the run that decides. By then, the prices of the extra coins had been downloaded, but no model had used them. The plan on the value of a forecast was logged ten seconds before its run, the plan on shorter memory 15 seconds.

## 2. Plans

Table 1 lists the plans. All times are Central European Time on December 23, 2026, and for rounds 4 and 5 on December 24. Later versions only add text at the end, so the earlier hash belongs to the first part of the same file.

**Table 1.** Plans and times. `Plan` links the text, `SHA-256` is the hash of the original, `Logged` the time in our log, `First results` the time of the first result file under this version, and `Changed` what differs in the published text.

| Plan | SHA-256 | Logged | First results | Changed |
|---|---|---|---|---|
| [First comparison](first-comparison/PLAN.txt) | `5014ec7bef231e46358c1705f0bc520789278282744101f707c711e8bccbbe08` | Not logged; file date 18:46:35 | 18:47:50 | Nothing |
| [Round 1](round-1/PLAN.txt) | `8f9e3dafde16f9483182af04e61f3de3104d29cae3b511a74e21cf27ff92fe3e` | Not logged; file date 19:21:12 | 19:21:22 | Nothing |
| [Round 1, confirmation](round-1/PLAN-CONFIRMATION.txt), first 1,336 bytes | `e3213a0436f7a97491a245b076693ddedf659f4717c9fd0bc3c6a2868a8bd17a` | 19:21:54 | 19:23:27 | Nothing |
| The same with its amendment | `cbdfbe07648780fe68bc2e4322af8a5b0c35b3710a66eecbcf105a61562035d6` | Not logged; file date 19:23:56 | 19:24:06 | Nothing |
| [Round 2](round-2/PLAN.txt) | `d312654d862bee4d5652dc973e1e3056df1828f5b0952a60a1c395c2a1c6013a` | 20:00:46 | 20:01:18 | Nothing |
| [Round 3, direction, first version](round-3-direction/PLAN-FIRST-SEALED.txt) | `3ee58794712315cd43ec0e1573e986ad8430e545896be44fcc64728400dbb79a` | 21:03:47 | No run | Nothing |
| [Round 3, direction](round-3-direction/PLAN.txt), first 13,704 bytes, with amendment 1 | `88d1eb090f4b348ed765f3cb309f7f2ed33d97232d9ee1d692402351d76d2564` | 21:13:03 | 21:16:08 | Nothing |
| The same with amendment 2 | `78a68dfdd48d7df0257e2ec8a2ba8ab0a7d4f72da26a24ca7b139c2014cfb709` | 21:21:41 | 21:22:39 | Line 81: a file name became a role |
| [Round 3, horizon](round-3-horizon/PLAN.txt), first 10,702 bytes | `64659845a96ba099d61aa38b2f7b34c89ba3290eceed5baef82132b180fd4c7b` | 20:58:11 | 21:00 | Nothing |
| The same with corrections, first 11,658 bytes | `986a2ab61c1e2d7a43532c4a95bc4e047c99834124dee4588ef6486b570411f9` | 21:07:43 | 21:09:04 | Nothing |
| The same with amendment A1, first 12,861 bytes | `41b7bfdb9c5756492cded52dd79c644e9e460a5f602bad3c5d0efd24e42446bd` | 21:12:51 | 21:14:24 | Nothing |
| The same with amendment A2 | `86e18c00ef8e5a455981fe36e87d6365786edcdf647b36d5bf18298a45716147` | 21:17:37 | 21:18:49 | Line 81: a name became a role |
| [Round 3, adaptive versions](round-3-adaptive/PLAN.txt) | `6e1dcd631df44626abd2612f00f841182b1a74f26978e073c906f92ac09f6a2d` | 20:59:58 | 21:05:01 | Line 11: a role was renamed |
| [Round 4, common plan](round-4-common/PLAN.txt) | `ff49003de04dacc6e724bb811ea388337e5a5dcb47a76611531e29a53967486c` | 00:55:18 | No run | Lines 2, 7 and 44: a name, a reference and local paths removed |
| [Round 4, networks](round-4-neural/PLAN.txt) | `cfc73dbac9f28860eb2067906cd7908687c63a37bb58ff407ec1d12815d4c229` | 01:28:35 | 01:40:14 | Line 3: a name became a role |
| [Round 4, risk models](round-4-risk/PLAN.txt) | `78c3c28ff5957537fade7bf6718bcbad071c3679e788f51e871109ae98e8c04d` | 01:00:28 | 01:12:09 | Nothing |
| Its [amendments](round-4-risk/AMENDMENTS.txt), first 915 bytes: three details fixed before the run | `2169e381239df2daecce7155fd0537240f1930466a7a005134ba80ea3ceb31db` | 01:11:19 | 01:12:09 | Nothing |
| The same with two notes written after the run | `ce453724caba87387e4fd050c29ef9991e34700468ddde2a1617a953b5a4c0c2` | 01:16:46 | No further run | Nothing |
| [Round 4, economic data](round-4-global/PLAN.txt), first 14,815 bytes | `81a90e1f05a434c4672d7889cf45ae80d6ea91e22ecf9c3353e5d31413b57a97` | 01:00:50 | No run | Nothing |
| The same with amendment 1, first 15,457 bytes | `e74d357fc1cf18ccc9a9ed2e371aa569b584f727068fc9a8ff42660c543c610d` | 01:04:18 | 01:10:49 | Nothing |
| The same with amendment 2, written after the run | `6d091a78e704e95c38dd68c0f5e1af2af81b0964135be95fe8568c7313d3376a` | 01:15:29 | 01:16 | Nothing |
| [Follow-up on other coins](round-4-coins/PLAN.txt) | `78d34968845df0c67302204e116479d12b910fc3753b844176f8ba68b82bcbe8` | 05:00:10 | 05:01:14 | Nothing |
| [Round 5, common plan](round-5-common/PLAN.txt) | `0a88a46c426f1db11dfc2f82723fba0471ab6d89f4361dfd95a47c7c607200fd` | 11:24:30 | No run | Lines 3, 31 and 35: a name, a reference and local paths removed |
| [Round 5, networks](round-5-networks/PLAN.txt) | `a2e99e87f39947feb11e84118de4ebb1b474058c6ee708a7d8d9322950b4acab` | 12:16:52 | 13:07:42 | Line 3: a name became a role; line 27: two sentences on terms of use removed |
| Its [amendments](round-5-networks/AMENDMENTS.txt), written during and after the run | `abf95e8cc5e48030ad73e045af5daeac02d56f9dc905ab0eb2ae5542d0d08424` | 13:44 | No further run | Nothing |
| [Round 5, value of a better forecast](round-5-value/PLAN.txt) | `6dd4b1a4c557461c5f8367e4036c01d617b16d30edbcc1ff0751d750e6a3df01` | 11:31:46 | 11:31:55 | Lines 29 and 31: words on access and publication removed |
| [Follow-up on shorter memory](round-5-memory/PLAN.txt) | `a51b11d18a695505de8634b21fad2c17e7923a7b2fd4718f5f44a8ecf7ddbcc5` | 13:47:55 | 13:48:10 | Line 1: a name became a role |

The command `run.py verify` checks every hash whose text is unchanged. The logs themselves are published as `HASHES.txt` in the folders of rounds 1, 3, 4 and 5; the one of round 1 also covers round 2. The logs of the networks of round 4 and of the value of a forecast use UTC, one hour behind the times above. They also list the hashes of programs, data and results.
