---
title: "PoW Security Models literature changelog"
document_type: "changelog"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models literature changelog

This changelog records intentional changes to the literature register of PoW Security Models and their consequences.

## CHG-20261207-003

```yaml
id: "CHG-20261207-003"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
breaking: false
```

Added `45` domain prior-art and protocol-specification records spanning asynchronous Nakamoto consensus (`Pass-Seeman-Shelat` EUROCRYPT 2017), DAA control and coin-hopping (`Kraft` 2016, `Meshkov-Chepurnoy-Jansen` 2017, `Aggarwal-Tan` 2019, `ArtForz` 2011, `ASERT` `aserti3-2d`, `LWMA`), P2P eclipse and cooperative pool games (`Heilman et al.` USENIX Security 2015, `Lewenberg et al.` AAMAS 2015, `Miller` 2013 feather-forks), template and soft-fork activation specs (`BIP-22`, `BIP-23`, `BIP-90`, `BIP-91`, `BIP-148`, `BIP-320`, `BIP-343`, Core `v0.21.1` Speedy Trial, Core `v28.0` full-RBF/TRUC/P2A, `0xb10c` template fingerprinting, `P2Pool`, `BetterHash`, `DATUM`, `Braidpool`, `Ordinals`/`Runes`), mining economics and fee markets (`Ma-Gans-Tourky`, `Halaburda-He-Li`, `Scharnowski-Shi`, `Houy` 2014, `Rizun` 2015, `Schar-Thurkauf-Yermack` 2026, `Lee` 2026, `Shao` 2026, `Wright` 2026), and deterministic simulation/RNG engineering (`Bernstein` 2008 ChaCha, `O'Neill` 2014 PCG, `Burley` 2020 hash-based Owen scrambling, `Lewis-Shedler` 1979 thinning, `Asmussen-Glynn` 2007, `Law` 2015, `Shadow-Bitcoin`, `IEEE Std 754-2019`, `Demmel-Nguyen` 2015); upgraded `capponi-2021-proof-work-cryptocurrencies` (`Management Science` 2023) and `sapirshtein-2015-optimal-selfish-mining` (`FC 2016`) to archival DOIs; updated `literature/README.md` (`0.2.2`, `1,216` total active records / `1,190` domain prior-art entries); and staged `646` verified primary downloads (`600` PDFs, `32` specs, `14` HTML snapshots) under gitignored `literature/downloads/`.

## CHG-20261207-002

```yaml
id: "CHG-20261207-002"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
breaking: false
```

Added `34` foundational stochastic, dependent-input Sobol/Shapley, market-impact, Spot Bitcoin ETP regulatory (`SEC Release 34-99306` and `34-103571`), CME crypto-carry, ASIC real-options, ERCOT frequency-regulation, and ES/CPA forecast-evaluation records, deduplicated the NBER working-paper duplicate of `cong-2020-decentralized-mining-centralized`, separated `capponi-2021-proof-work-cryptocurrencies` hardware concentration from `capponi-2022-evolution-blockchain-lit` transaction routing, updated `literature/README.md` (`0.2.1`, `1,171` total active records / `1,145` domain prior-art entries), and staged `614` local primary full-text artifacts under gitignored `literature/downloads/`.

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "feature"
scope:
  - "literature/"
breaking: false
```

Populated the Milestone `M1` scientific and technical prior-art corpus with `1,140` multi-registry-verified, evaluated `reference-record` entries (`240` `Tier S`, `784` `Tier A`, `115` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,166` total active records across Pillars `P01`–`P10`), updated `literature/README.md` (`0.2.0`), and staged `602` verified primary full-text artifacts (`575` PDFs, `16` protocol/code specs, `11` HTML snapshots) plus `1,140` SHA-256 metadata snapshots locally under gitignored `literature/downloads/`.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "literature/"
breaking: false
```

Project Scaffolder created the literature register of PoW Security Models from template revision 0.5.4 of standard set 2.0.1.
