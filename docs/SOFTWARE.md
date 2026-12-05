---
title: "PoW Security Models software"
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
# PoW Security Models software

This document separates required software pins and accepted version constraints of PoW Security Models from locally observed installations, distinguishing `development-tool` artifacts from `runtime` dependencies (`DOC-058`, `DOC-059`). Discovery changes `observed` fields only and never alters declared pins. Stateful instances, endpoints, credentials, quotas, and hardware belong in [RESOURCES](RESOURCES.md).

## 1. Supported platforms

The project records explicit operating-system and CPU-architecture targets (for example `linux-x86_64`, `linux-aarch64`, `macos-aarch64`, `macos-x86_64`) in each software record alongside the `version_check` command and neutral installation `source`.

## 2. Software records

Each `yaml software` record validates against `software.schema.json`, and declared pins cross-check against language-root pin files and `project-manifest.json`. A missing observation does not prove that an artifact is installed, and an observation never creates a requirement.

### 2.1 SW-01 git

```yaml software
id: SW-01
tool: git
role: runtime
purpose: Version control
pin: null
constraint: null
observed: 2.56.1
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- git
- --version
resources: []
```

### 2.2 SW-02 project-scaffolder

```yaml software
id: SW-02
tool: project-scaffolder
role: development-tool
purpose: Check against the standard set
pin: 2.0.1
constraint: null
observed: 2.0.1
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
resources: []
```

### 2.3 SW-03 gitleaks

```yaml software
id: SW-03
tool: gitleaks
role: development-tool
purpose: Secret scan in `check-fast`
pin: null
constraint: null
observed: 8.30.1
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- gitleaks
- version
resources: []
```

### 2.4 SW-04 shellcheck

```yaml software
id: SW-04
tool: shellcheck
role: development-tool
purpose: Lint of the shell scripts
pin: null
constraint: null
observed: 0.12.0
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- shellcheck
- --version
resources: []
```

### 2.5 SW-05 typos

```yaml software
id: SW-05
tool: typos
role: development-tool
purpose: Spelling check against `.typos.toml` in `check-fast`
pin: null
constraint: null
observed: 1.53.0
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- typos
- --version
resources: []
```

### 2.6 SW-06 taplo

```yaml software
id: SW-06
tool: taplo
role: development-tool
purpose: Formatting of TOML files
pin: null
constraint: null
observed: 0.10.0
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- taplo
- --version
resources: []
```

### 2.7 SW-07 rust

```yaml software
id: SW-07
tool: rust
role: development-tool
purpose: Compiler, Cargo, Clippy, and rustfmt
pin: 1.100.1
constraint: null
observed: 1.100.1
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- rustc
- --version
resources: []
```

### 2.8 SW-08 cargo-deny

```yaml software
id: SW-08
tool: cargo-deny
role: development-tool
purpose: Supply-chain audit in `check-full`
pin: null
constraint: null
observed: 0.22.3
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- cargo
- deny
- --version
resources: []
```

### 2.9 SW-09 cargo-llvm-cov

```yaml software
id: SW-09
tool: cargo-llvm-cov
role: development-tool
purpose: Line coverage in `check-full`
pin: null
constraint: null
observed: 0.9.3
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- cargo
- llvm-cov
- --version
resources: []
```

### 2.10 SW-10 cargo-mutants

```yaml software
id: SW-10
tool: cargo-mutants
role: development-tool
purpose: Mutation testing in `check-deep`
pin: null
constraint: null
observed: 27.1.0
platforms:
- linux-x86_64
- macos-aarch64
source: Install from the upstream distribution or a platform package manager.
version_check:
- cargo
- mutants
- --version
resources: []
```
