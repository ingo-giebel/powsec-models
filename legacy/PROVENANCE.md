---
title: "PoW Security Models v1.2.0 archival provenance"
document_type: "operations-guide"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models v1.2.0 archival provenance

This guide records where the archived `v1.2.0` baseline comes from, which files under [legacy](README.md) are byte-identical to that baseline, which text sources received whitespace-only normalization during the December 2026 repository migration, and how milestone `M3` head-to-head backtests must consume the baseline.

## 1. Authoritative baseline reference

The authoritative historical baseline for every artifact in this content area is the `v1.2.0` release of February 17, 2026, identified by the Git tag `v1.2.0` (commit `dc836b1`) and by the Zenodo record `DOI: 10.5281/zenodo.18675186` (concept `DOI: 10.5281/zenodo.18673975`). The tag is immutable, so any file listed in Table 1 or Table 2 can be compared against it with `git show v1.2.0:<path>`, where the historical root paths are `<file>` for the simulation scripts, `output/<file>` for generated outputs, and `paper/<file>` for manuscript sources.

## 2. Byte-identical simulation, output, and manuscript artifacts

The files in Table 1 are archived with exactly the bytes stored at tag `v1.2.0`. Table 1 lists each archived path, its role, and the SHA-256 digest computed on disk with `shasum -a 256` on December 6, 2026; each digest equals the digest of the corresponding blob at tag `v1.2.0`. Any change to one of these files is a provenance break and must be reverted, never edited in place.

**Table 1.** Byte-identical archived artifacts. `Archived path` is the file under `legacy/`, `Role` states what it holds, and `SHA-256 digest` is the digest of the archived bytes.

| Archived path | Role | SHA-256 digest |
|---|---|---|
| legacy/python-v1/__init__.py | Simulation package marker | `sha256:aa99f4f638f844ee8fc4bed16719961f6caeffdfe9ee123734d825c8f7db0a75` |
| legacy/python-v1/miner_stress.py | Miner stress-test simulation module | `sha256:9c5f2ce923dea576bacce7f21077a96dc5208e1344904f5952e7c3dabcdf9e45` |
| legacy/python-v1/hashrate_concentration.py | Hashrate concentration simulation module | `sha256:f231a8a6b61d3681350c22e39c1ae54740ba992f18b19ecb69fc6fe410787b93` |
| legacy/python-v1/content_pollution.py | Content pollution simulation module | `sha256:ff8854dcd60452b8f2f5af297741026f7e5140d7f41eb3fd0eea98c12239b38a` |
| legacy/python-v1/institutional_exit.py | Institutional exit simulation module | `sha256:dfdd6682826629363d3310e065bae110bf6bf61e2560784e8f2b5169a9c8ae95` |
| legacy/python-v1/requirements.txt | Python dependency list (unpinned) | `sha256:74e5dbe7a50fe7cc3fa71801600807daacc4b8f6f6107a4e81eeba39d83d9a84` |
| legacy/python-v1/output/stress_test_data.csv | CSV output, miner stress test | `sha256:73b187461af9b6e817073c2829ee5b017ff8c89183e7c1094c5c92ab4ffde853` |
| legacy/python-v1/output/content_pollution_data.csv | CSV output, content pollution | `sha256:c77a02614d50976891808fa133838b1fae4e5bbe7c71600f51b0e69432bc7bc4` |
| legacy/python-v1/output/hashrate_concentration_data.csv | CSV output, hashrate concentration | `sha256:6729e214f53c0c41797ec71503362f4aa181ab46a8f1eb3cd45bee70fd94cb7d` |
| legacy/python-v1/output/institutional_exit_cascade.csv | CSV output, institutional exit cascade | `sha256:b888daf7b66f54df1da42da5f7a484c3c48fd2ebea1c2025dd55fd3aadf70b58` |
| legacy/python-v1/output/institutional_exit_risk.csv | CSV output, institutional exit risk | `sha256:0dbf86c964e562b6e2450a753ea11d4db88482bb04b3ca699ea2e258619c7a63` |
| legacy/python-v1/output/stress_test.pdf | Vector figure, miner stress test | `sha256:e4b59958c70318ba3201109dd9842f1a5c3d6c2b94590b69461c7df7eff527ba` |
| legacy/python-v1/output/content_pollution.pdf | Vector figure, content pollution | `sha256:daca4356c420a5e25d989192d5983096df9f7e871af7b3273efe0e4480c1f962` |
| legacy/python-v1/output/hashrate_concentration.pdf | Vector figure, hashrate concentration | `sha256:cd645f1a632c6afef2ecf7058d7328d5937a89a706c3b660fd0bb51683129f24` |
| legacy/python-v1/output/institutional_exit.pdf | Vector figure, institutional exit | `sha256:a31169872c10b806bbf6960add032e9df0029dc48300d0092bf5252095e4590b` |
| legacy/python-v1/output/bitcoin_mining_flow.pdf | Vector figure, Bitcoin mining flow | `sha256:d7d6c7a96bbe0e76dc6946f7c66529df2969a5db6bffb8b43ab3f35e421e58ec` |
| legacy/python-v1/output/fee_market_thermostat.pdf | Vector figure, fee market thermostat | `sha256:51a3cd8976f0d6f5c30bcb6d2c6607367b10f4232bf929ab6362821e716d0a0e` |
| legacy/python-v1/output/risk_vector_map.pdf | Vector figure, risk vector map | `sha256:e180464f254e6711f3d8f64a3aa114164f1d4f0f93ffa635c8d6052605507564` |
| legacy/paper-v1/paper.pdf | Compiled February 2026 manuscript | `sha256:f37a241a39ca0865e8bb697405ff9d81b8465d8d3150651f4b3b1b6e0a7ff00c` |

## 3. Text-normalized archival sources and M3 scoring rule

Six manuscript text sources are not byte-identical to tag `v1.2.0` because the repository migration to Project Scaffolder `2.0.1` (commit `821ab4a`) applied its text formatting rules `FMT-001` (trailing whitespace) and `FMT-002` (final newline) to them. Table 2 lists each normalized archived path, the SHA-256 digest of the original blob at tag `v1.2.0`, and the normalization applied. Although no mathematical prose or numerical constants were altered, two physical layout effects must be noted:

1. In `legacy/paper-v1/paper.qmd` (lines 28–30), `FMT-001` stripped trailing double spaces (`"  "`) that act as Markdown hard line breaks (`<br>`) in Quarto metadata/header lines.
2. In `legacy/paper-v1/paper.tex` (for example, line 453 `\includegraphics{../output/bitcoin_mining_flow.pdf}`), relative figure include paths reflect the historical `v1.2.0` layout (`paper/` sibling to `output/`) rather than the split archive (`legacy/paper-v1/` vs. `legacy/python-v1/output/`).

Consequently, `legacy/paper-v1/` is an **archival inspection tree rather than a drop-in in-place rebuild directory**: the byte-identical compiled `legacy/paper-v1/paper.pdf` and all frozen `legacy/python-v1/output/*.csv` and `*.pdf` artifacts in Table 1 are completely unaffected, and any exact historical source rebuild must check out immutable tag `v1.2.0` (`dc836b1`).

**Table 2.** Text-normalized archival sources. `Archived path` is the file under `legacy/paper-v1/`, `v1.2.0 blob SHA-256` is the digest of the unnormalized blob at tag `v1.2.0`, and `Archival normalization` states what changed.

| Archived path | v1.2.0 blob SHA-256 | Archival normalization |
|---|---|---|
| legacy/paper-v1/paper.qmd | `sha256:c30aa1b442d9930eebb273f93c00c93f809826c89f13c136116d87ea8d5ef17d` | Trailing whitespace removed |
| legacy/paper-v1/paper.tex | `sha256:639dcc12da4de4be0bae9522083daae449b344ffa828033327856ada94bca150` | Trailing whitespace removed |
| legacy/paper-v1/create_infographics.py | `sha256:4fac7b00f0cc69844ac8d81929276644666a2cf55966b566328183a0244257b5` | Trailing whitespace removed |
| legacy/paper-v1/orcidlink.sty | `sha256:2941c36b772ae89cbcaca60fb14d888b59e41733c6255c5a0ef23043c190bc74` | Trailing whitespace removed |
| legacy/paper-v1/_extensions/arxiv/orcidlink.sty | `sha256:2941c36b772ae89cbcaca60fb14d888b59e41733c6255c5a0ef23043c190bc74` | Trailing whitespace removed |
| legacy/paper-v1/_extensions/arxiv/shortcodes.lua | `sha256:a4caf914069e32934858b013c0e7ab2e0d2cbba11cdf2159d2b95edf2aadb538` | Trailing whitespace removed; final newline added |

The dependency list `legacy/python-v1/requirements.txt` is byte-identical to the baseline and carries unpinned package names (`pandas`, `numpy`, `matplotlib`, `scipy`, `yfinance`, `requests`) from the February 2026 environment, so re-executing the `v1.2.0` Python modules today does not reliably reproduce the archived numbers.

The binding `M3` rule follows from that gap: head-to-head backtests score the immutable `v1.2.0` CSV outputs listed in Table 1 directly and never re-execute the unpinned Python dependencies. A backtest is valid only if the SHA-256 digest of each consumed CSV still equals the digest in Table 1. Exact historical source bytes, including the unnormalized text sources in Table 2, remain retrievable from tag `v1.2.0` (`dc836b1`).
