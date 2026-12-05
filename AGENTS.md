---
title: "PoW Security Models agent instructions"
document_type: "operations-guide"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models agent instructions

Before any project work, read [BINDING-REQUIREMENTS](BINDING-REQUIREMENTS.md). Stop and obtain the design authority's explicit decision before departing from any requirement.

These instructions govern every contributor working on PoW Security Models; the generated standards in [docs](docs/README.md) apply in addition, and the design authority's decisions take precedence over both.

## 1. Phase and authority

PoW Security Models tracks its current milestone and status in [PROJECT-STATUS](docs/PROJECT-STATUS.md). Ingo Giebel is the design authority and decides requirements, standards, releases, and every open decision.

## 2. Checkout and branch

Work relative to the repository checkout (`github/ingo-giebel/powsec-models`) on the default branch `main`. Additional worktrees are siblings of the checkout named `<repository>-issue-<number>`. Place disposable notes, dry runs, and diagnostics in the gitignored `scratch/` directory rather than in `docs/`.

## 3. Language and standards

All prose, comments, identifiers, and generated content use American English (`en-US`). Contributors follow the generated standards and never edit them by hand; project-specific rules belong in extension standards, and approved deviations in manifest waivers.

## 4. Secrets

Credentials are resolved at run time through the locators of the machine-local file `secrets-config.json`, which [secrets-config.schema.json](secrets-config.schema.json) describes and Git ignores. No credential, local filesystem path, or private account appears in a remote URL, a command-line argument, a log, or a committed file.

## 5. Validation lanes and commits

Run `programs/shell/check-fast.sh` for every change and `programs/shell/check-full.sh` before integration.

Use the project's configured Deep lane for release mutation qualification.

Commit subjects follow `type(scope): summary`. Record the change in each affected directory and stage explicit paths for linear integration (`VCS-004`).


## 6. Other projects

Other projects remain read-only reference material unless the operator explicitly instructs otherwise.
