---
title: "PoW Security Models resources"
document_type: "operations-guide"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models resources

This document records the stateful services, endpoints, accounts, credentials, quotas, schedules, storage, and hardware that PoW Security Models needs. Installed software and its version pins belong in [SOFTWARE](SOFTWARE.md); a mixed dependency has linked entries in both documents.

## 1. Resource inventory

This project declares no resources.

## 2. Verification

Add each resource below a `### RES-NN <title>` heading as a fenced `yaml res` record conforming to `resources.schema.json`. An endpoint default is loopback, a public vendor endpoint, or `<set-in-config>`; machine-local values belong in the user's configuration at `resources.<project>.<RES-NN>`. Record credential locators and scopes, never credential values.

The ordinary checker validates the records without executing their commands or contacting their endpoints. Resource commands run only through an explicit `project-scaffolder resources verify` request for a checkout trusted in machine-local configuration. Each command is previewed and invoked as an argument vector with its recorded timeout; it is not run through a shell. A `read_only: true` declaration is an assertion by the author, not a sandbox or proof of harmlessness.
