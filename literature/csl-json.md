---
title: "CSL-JSON schema of the Citation Style Language, version 1.0.2"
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
reference_key: "csl-json"
---
# CSL-JSON schema of the Citation Style Language, version 1.0.2

This record identifies the CSL-JSON schema 1.0.2 of the Citation Style Language as an authoritative source of PoW Security Models, states the scope that was inspected, and bounds its use in this project; [README](README.md) indexes all records.

## 1. Citation

Citation Style Language. (2022). *CSL-JSON schema* (Version 1.0.2) [Computer software]. GitHub. Retrieved November 11, 2026, from [primary source](https://github.com/citation-style-language/schema).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "csl-json",
  "type": "software",
  "title": "CSL-JSON schema",
  "author": [
    {
      "literal": "Citation Style Language"
    }
  ],
  "version": "1.0.2",
  "publisher": "GitHub",
  "URL": "https://github.com/citation-style-language/schema",
  "issued": {
    "date-parts": [
      [
        2022,
        1,
        2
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
