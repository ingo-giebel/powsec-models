---
title: "SPDX License List, version 3.29.0"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-11-11"
reference_key: "spdx-license-list"
---
# SPDX License List, version 3.29.0

This record identifies the SPDX License List 3.29.0 as an authoritative source of PoW Security Models, states the scope that was inspected, and bounds its use in this project; [README](README.md) indexes all records.

## 1. Citation

SPDX Legal Team. (2026). *SPDX license list* (Version 3.29.0). The Linux Foundation. Retrieved November 11, 2026, from [primary source](https://spdx.org/licenses/).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "spdx-license-list",
  "type": "webpage",
  "title": "SPDX license list",
  "author": [
    {
      "literal": "SPDX Legal Team"
    }
  ],
  "version": "3.29.0",
  "publisher": "The Linux Foundation",
  "URL": "https://spdx.org/licenses/",
  "issued": {
    "date-parts": [
      [
        2026,
        9,
        16
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        11,
        11
      ]
    ]
  }
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Project Scaffolder seeded this record from its own register on 2026-12-05; PoW Security Models inspects the scope that it relies on when it first applies the source and records it here.

## 4. Project use and limits

PoW Security Models uses the source through its capability modules `rust` and `shell`; the project states the limits of that use when it first relies on the source.
