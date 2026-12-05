---
title: "PoW Security Models literature"
document_type: "reference-index"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models literature

Use this register to identify the sources behind PoW Security Models and understand where the project relies on each one. Each source has one record directly in this directory. Project-specific requirements and decisions belong in the concepts that cite the record.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [apa-style](apa-style.md) | Reference record of Publication Manual of the American Psychological Association, seventh edition |
| [apache-license](apache-license.md) | Reference record of Apache License, Version 2.0 |
| [bash](bash.md) | Reference record of GNU Bash Reference Manual |
| [cargo-deny](cargo-deny.md) | Reference record of cargo-deny |
| [cargo-llvm-cov](cargo-llvm-cov.md) | Reference record of cargo-llvm-cov |
| [cargo](cargo.md) | Reference record of The Cargo Book |
| [clippy](clippy.md) | Reference record of Clippy documentation |
| [commonmark](commonmark.md) | Reference record of CommonMark Spec, version 0.31.2 |
| [csl-json](csl-json.md) | Reference record of CSL-JSON schema of the Citation Style Language, version 1.0.2 |
| [git](git.md) | Reference record of Git Reference Manual |
| [github-flavored-markdown](github-flavored-markdown.md) | Reference record of GitHub Flavored Markdown Spec, version 0.29-gfm |
| [gitleaks](gitleaks.md) | Reference record of Gitleaks |
| [json-schema](json-schema.md) | Reference record of JSON Schema, draft 2020-12 |
| [posix-shell](posix-shell.md) | Reference record of POSIX.1-2024 Shell Command Language |
| [rfc-2119](rfc-2119.md) | Reference record of Key words for use in RFCs to Indicate Requirement Levels (RFC 2119) |
| [rfc-8174](rfc-8174.md) | Reference record of Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words (RFC 8174) |
| [rfc-8259](rfc-8259.md) | Reference record of The JavaScript Object Notation (JSON) Data Interchange Format (RFC 8259) |
| [rust-language](rust-language.md) | Reference record of The Rust Reference |
| [rustfmt](rustfmt.md) | Reference record of rustfmt |
| [rustup](rustup.md) | Reference record of The rustup book |
| [semantic-versioning](semantic-versioning.md) | Reference record of Semantic Versioning 2.0.0 |
| [shellcheck](shellcheck.md) | Reference record of ShellCheck |
| [spdx-license-list](spdx-license-list.md) | Reference record of SPDX License List, version 3.29.0 |
| [taplo](taplo.md) | Reference record of Taplo |
| [toml](toml.md) | Reference record of TOML v1.1.0 |
| [yaml](yaml.md) | Reference record of YAML version 1.2, revision 1.2.2 |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Record structure

Every record is a file `<key>.md` with the document type `reference-record` and the following parts:

- the keys `last_verified` and `reference_key` after `parent`;
- an APA citation with a link to the primary source;
- the canonical metadata in CSL-JSON;
- the inspected scope; and
- the use in the project and its limits.
