---
title: "Contributing to PoW Security Models"
document_type: "operations-guide"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Contributing to PoW Security Models

This guide states how changes to PoW Security Models are made, recorded, licensed, and published.

## 1. Change sequence

Every behavioral change updates its owning contract first, then its tests, and then its implementation, as rule `ENG-001` of the engineering standard requires.

The lane `programs/shell/check-fast.sh` passes for every change, and `programs/shell/check-full.sh` passes before integration.

## 2. Change records

Every change adds a `CHG-YYYYMMDD-NNN` entry to the CHANGELOG of each affected directory, newest first, with the fields that the documentation standard defines.

## 3. Licensing of contributions

Contributions to software, configuration, and schemas are licensed under the MIT License ([LICENSE](LICENSE.md)). Contributions to the manuscript and the project-authored figures under [paper](paper/README.md) are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (`CC-BY-4.0`). [NOTICE](NOTICE.md) records the copyright notice, and [ATTRIBUTIONS](docs/ATTRIBUTIONS.md) records the third-party attributions.

## 4. Forge policy

The canonical repository is `ingo-giebel/powsec-models` on GitHub, and only that repository accepts changes. A mirror publishes only what its mirror mode allows once the design authority activates it, and no change is merged on a mirror.
