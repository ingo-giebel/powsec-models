---
title: "PoW Security Models plans of the forecast tests"
document_type: "evidence"
status: "current"
version: "0.13.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models plans of the forecast tests

This document lists the plans of the forecast tests with their hashes and times, so that a reader can see what we fixed before each run and what we changed later. The plans are stored as text files, because this keeps their original bytes.

## 1. What the times prove

Plans were written before each run. None was deposited in an external public registry, and only our own records show the order. For four plans with main tests we have no record that a hash existed before the run: the first comparison (37 main tests), the development part of Round 1 (12), Round 18 (6), and Round 20 (9), together 64 of 338. The simple rules for the 12 comparisons in `S01` were fixed after the first forecast.

**The times are not independently verified.** For the first comparison and the development part of Round 1, we have only file dates. The Round 1 plan and program carry the same file date, ten seconds before the result. For Rounds 18 and 20, `HASHES.txt` records the plan hash without a time. A file date or an undated hash does not establish when the hash was made. The daily forecasts are different: the public version history shows when each one appeared.

**Two other plans have evidence outside the log.** Round 15 has a commit with the plan and its hash, `591e2da`. By its author time, 02:30:53, it is earlier than the commit with the first result, `28aa2ef`, with the author time 02:33:25. Both commits were rewritten later that day and carry the commit time 11:49:46, so the published history alone does not show the order. In Round 19, the program checks the plan against the stored hash before running and writes that hash into its results. Table 1 gives the original hash; the published plan and its seal reflect a later wording change.

**In round 2, the program was finished after the download.** The plan was logged at 20:00:46. The data arrived by 20:00:54, and the program was last saved at 20:00:58.

**In round 4, the plans were logged seconds before the data.** The first economic file arrived one second after the first version of that plan was logged, the prepared prices of the networks 44 seconds after theirs. All programs that decided were logged before their run. One program of the networks was changed in between: it now drops an unfinished day.

**In round 5, all prices but those of the 16 extra coins had been used before.** The plan of the networks was logged a few seconds before the run that decides. By then, the prices of the extra coins had been downloaded, but no model had used them. The plan on the value of a forecast was logged ten seconds before its run, the plan on shorter memory 15 seconds.

**The strategy tests used only known years.** The plan of the first one was logged about two minutes before its choice and four minutes before its result, the plans of the other two half a minute before their first results. The programs and the data on which these plans rest existed before. In the third test, the program for the inputs was extended after the first results, to add another coin; the logged version was not kept. The plan of the fourth test was logged about one minute before its first result; the end values of the earlier models were known by then. The plans of the second wave of the third test and of the checks of the first test were not logged.

## 2. Plans

Table 1 lists the plans. All times are Central European Time on December 23, 2026, on December 24 for rounds 4 and 5 and strategy tests 1 to 8, on December 25, 2026 for strategy test 9 and Round 14 simulation repair, on December 26, 2026 for Rounds 15, 16 and 17, and on December 27, 2026 for Rounds 18, 19 and 20. Later versions only add text at the end, so the earlier hash belongs to the first part of the same file.

**Table 1.** Plans and times. `Plan` links the text, `SHA-256` is the hash of the original, `Logged` the time in our log or other available evidence, `First results` the time of the first result file under this version, and `Changed` what differs in the published text. The times of the first results are file times. Where no published log or note repeats one, only our own copy of the file shows it.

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
| [Strategy test 1](round-5-strategy/PLAN.txt) | `e87eea1390e53f0e4fed9b725d9ef8b06d2add7d6eed961d9f1bbd43b6bf7f9e` | 13:25:56 | 13:27:41 | Line 1: a reference removed |
| Its [checks](round-5-strategy/PLAN-CHECKS.txt), written after the first result | `6717dbbc276ddf2d572aa74b07d4a074f8a31658672d234d3e4fbeedd6160f11` | Not logged; file date 13:38:55 | 13:42:13 | Nothing |
| [Strategy test 2](round-6-strategy/PLAN.txt) | `542b80684ac6e3264c02e0a88c651a667bb2fac7ba33eefd333f6cbe55cb8bcc` | 14:30:11 | 14:30:41 | Lines 1 and 5: a name and references removed |
| Its [second wave](round-6-strategy/PLAN-B.txt), written after the first results | `ee389a8be07613c9a544eca53e89f8ad7a7ca9c1d56487cbea9b7e907817be75` | 14:44:24 | 14:54:19 | Nothing |
| [Strategy test 3](round-7-strategy/PLAN.txt) | `c9f4a37b6e9b0e0214e7aa9d3ed88b26923fa168c3b1e91fa348c2bf03328557` | 15:42:45 | 15:43:11 | Lines 2 and 30: a name and a reference removed |
| Its [second wave](round-7-strategy/PLAN-B.txt), written after the first results | `9e47e5a0d5abf4c9725230e449a4b1929e1cf862a1f10ce74d8d6c5f589be510` | Not logged; file date 15:47:57 | 15:50:09 | Nothing |
| [Strategy test 4](round-8-strategy/PLAN.txt) | `4b670e5bef4b948fbbd69e7f3c7788494d3faf46ae37d7eec5511264a819c819` | 19:05:06 | 19:06 | Lines 2 and 9: a name and a reference removed |
| Its [second wave](round-8-strategy/PLAN-B.txt), written after the first results | `fc12417e0decaa6b478715e35abe0e5830383d156f81da2e3b5937b14748574a` | 19:10:18 | 19:10:32 | Nothing |
| [Strategy test 5](round-9-strategy/PLAN.txt) | `a24c5e3a657b58ccfbed1865d32e5080dc9551c41f33488494b235c7abe07a78` | 19:57:36 | 20:00:34 | Line 2: a name and a reference removed |
| [Strategy test 6](round-10-strategy/PLAN.txt) | `33679f095989c4d6e2a5c01c7cd1aee73e9de007a8ae8f99b1e64a6385d953c4` | 21:03:55 | 21:06 | Line 2: a name and a reference removed |
| [Strategy test 7](round-11-strategy/PLAN.txt) | `2e20bd8ee53ce4498b06c77f5de4a280fbd05902583846295682d014948cf43c` | 22:58:23 | 23:00 | Line 2: a name and a reference removed |
| [Strategy test 8](round-12-strategy/PLAN.txt) | `18c2b9bd750f4fb3f5933ffc7f4bab59a657eaec771c713bbf8d68b353dac8bf` | 23:41:15 | 23:44 | Line 2: a name and a reference removed |
| [Strategy test 9](round-13-strategy/PLAN.txt) | `a50717261bf2e767094d22200747fa6134621c8ea82aee1499acd47c3895011e` | 2026-12-25 14:51:00 | 2026-12-25 15:59:56 (forecasts) / 16:00 (validation & test) | Line 70: a word became a role |
| Its [amendments](round-13-strategy/AMENDMENTS.txt), first 4,068 bytes: replacement run before scoring | `3dfba0b0cbf602964afeef62a2bdf20c7e6be54006c5890dd4a5c8f477878f9c` | 2026-12-25 15:39:58 | 2026-12-25 15:59:56 | Post-run recalculation findings appended; first 4,068 bytes unchanged |
| [Round 14, coupled simulation repair and December holdout](round-14-simrepair/PLAN.txt) | `b8f0357e9eb26b0aa44b0b62f44f57ab8b284e53ed170fd4c093a9e95aadd646` | 2026-12-25 16:36:41 | 2026-12-25 16:43:35 (`calib14.json`) / 16:46:26 (`hindcast14.json`) / 16:47:04 (`holdout14.json`) | Nothing |
| Its [pre-score deviation note](round-14-simrepair/DEVIATIONS.txt): missing miner power-tariff disclosures | `e0b7bf4bb7617e18a57e5e8da132b148ca9471a9e069c02acdea4964db2d74fd` | 2026-12-25 16:40:42 | 2026-12-25 16:43:35 | Nothing |
| [Round 15, networks that change while learning](round-15-selfmod/PLAN.txt) | `3837f083b6629901b58811f8b1e98e46270d0e860d891b0d4fe397fc7ccaed15` | Not logged; committed with its hash in `591e2da` (author time 02:30:53, before `28aa2ef` at 02:33:25; both carry the rewritten commit time 11:49:46, so the published history alone does not show the order) | 2026-12-26 (`val15.json`, `test15.json`, `crypto15.json`) | Nothing |
| [Round 16, time-delay networks and future windows](round-16-tdnn/PLAN.txt) | `ed76e58582eef509e35da02e939179e57b9d81cc5f86f19ec951a2153d60abb7` | 2026-12-26 02:37:39 | 2026-12-26 03:21:33 (`val16.json`) / 04:22:13 (`test16.json`) | Nothing |
| Its [pre-lock boundary correction](round-16-tdnn/AMENDMENTS.txt) | `690a6b1584cdab9356227bda22c52dd86fc3347b28f5ef74f540fa1a5f384812` | 2026-12-26 03:11:40 | 2026-12-26 03:21:33 (`val16.json`) | Nothing |
| [Round 17, Buy/Sell/Hold rules and direct neural policies](round-17-policy/PLAN.txt) | `ef7fc9bf7984bd6117d40b870cd22b1db4782530a22f5ed286c214ff6928b03c` | 2026-12-26 02:34:06 | 2026-12-26 02:46:45 (`val17.json`) / 02:57:41 (`test17.json`) | Abbreviated hysteresis threshold key names spelled out as `exit_threshold`/`enter_threshold` (published `1f1401df…`) |
| [Round 18, multi-horizon neural forecasting and allocation](round-18-horizons/PLAN.txt) | `382dcbce02937cdc4fe78783337eeb19b5342bd90b2c8433291da70287b81372` | Not logged; sealed in `HASHES.txt` without a time | 2026-12-27 (`val18.json`, `test18.json`, `wave2_controls18.json`) | Nothing |
| [Round 19, self-organizing and self-modifying networks](round-19-selforg/PLAN.txt) | `d16eae7949332d9fff6ad26732500e2eef568839b5e55969ea5b932dc52e73b1` | Not logged; the program refuses to run unless the plan matches the stored hash in `HASHES.txt` and writes it into both results as `plan_sha256` | 2026-12-27 (`val19.json`, `test19.json`) | Line 52: a name became a role (published `cfa75384…`) |
| Its [amendments and post-hoc correction plan](round-19-selforg/AMENDMENTS.txt) | `e2744a7e05dd172a21becc945d9d26caa30d0df1a9e821631669ca3067f98a7c` | Not logged; committed before `correction19.json` by author time (00:50:38 vs. 01:05:50); both commits carry the commit time 01:44:09 | 2026-12-27 (`correction19.json`) | Nothing |
| [Round 20, safe-Rust coupled cyclic dual-NN policies (Wave 2)](round-20-coupled-rust/PLAN.txt) | `43a9f3ca568a65b007c6a45039faecbb7f477e178bfdb4ede5f4f048688adda0` | Not logged; sealed in `HASHES.txt` without a time (supersedes Wave-1 `7c843135…`) | 2026-12-27 (`results20.json`, `ablation20.json`, `controls20.json`) | Nothing |

The command `run.py verify` checks every hash whose text is unchanged. The logs themselves are published as `HASHES.txt` in the folders of rounds 1, 3, 4 and 5 and of the strategy tests; the one of round 1 also covers round 2. The logs of the networks of round 4, of the value of a forecast and of the first strategy test use UTC, one hour behind the times above. They also list the hashes of programs, data and results.
