---
title: "JSON Schema, draft 2020-12"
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
reference_key: "json-schema"
---
# JSON Schema, draft 2020-12

This record identifies JSON Schema draft 2020-12 as an authoritative source of PoW Security Models, states the scope that was inspected, and bounds its use in this project; [README](README.md) indexes all records.

## 1. Citation

Wright, A., Andrews, H., Hutton, B., & Dennis, G. (2022). *JSON Schema: A media type for describing JSON documents* (Internet-Draft draft-bhutton-json-schema-01). Internet Engineering Task Force. Retrieved November 11, 2026, from [primary source](https://json-schema.org/draft/2020-12).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "json-schema",
  "type": "report",
  "title": "JSON Schema: A media type for describing JSON documents",
  "author": [
    {
      "family": "Wright",
      "given": "Austin"
    },
    {
      "family": "Andrews",
      "given": "Henry"
    },
    {
      "family": "Hutton",
      "given": "Ben"
    },
    {
      "family": "Dennis",
      "given": "Greg"
    }
  ],
  "number": "draft-bhutton-json-schema-01",
  "publisher": "Internet Engineering Task Force",
  "URL": "https://json-schema.org/draft/2020-12",
  "issued": {
    "date-parts": [
      [
        2022,
        6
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
