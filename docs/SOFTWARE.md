---
title: "PoW Security Models software"
document_type: "operations-guide"
status: "current"
version: "0.6.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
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

### 2.11 SW-11 cargo-nextest

```yaml software
id: SW-11
tool: cargo-nextest
role: development-tool
purpose: Default affected-test runner for the change-scoped mutation policy
pin: null
constraint: null
observed: 0.9.154
platforms:
- linux-x86_64
- macos-aarch64
source: Install the upstream nextest binary or a platform package.
version_check:
- cargo-nextest
- --version
resources: []
```

### 2.12 SW-12 quarto

```yaml software
id: SW-12
tool: quarto
role: development-tool
purpose: Render the standalone manuscript from Quarto source
pin: null
constraint: null
observed: 1.11.9
platforms:
- linux-x86_64
- macos-aarch64
source: Install the Quarto CLI from its upstream distribution.
version_check:
- quarto
- --version
resources: []
```

### 2.13 SW-13 xelatex

```yaml software
id: SW-13
tool: xelatex
role: development-tool
purpose: Compile the manuscript PDF with XeLaTeX (XeTeX from TeX Live 2026)
pin: null
constraint: null
observed: 3.141592653-2.6-0.999998
platforms:
- linux-x86_64
- macos-aarch64
source: Install TeX Live or MacTeX with XeTeX.
version_check:
- xelatex
- --version
resources: []
```

### 2.14 SW-14 rsvg-convert

```yaml software
id: SW-14
tool: rsvg-convert
role: development-tool
purpose: Convert backtest SVG figures to vector PDFs for XeLaTeX
pin: null
constraint: null
observed: 2.63.5
platforms:
- linux-x86_64
- macos-aarch64
source: Install librsvg from a platform package manager.
version_check:
- rsvg-convert
- --version
resources: []
```

### 2.15 SW-15 python

```yaml software
id: SW-15
tool: python
role: development-tool
purpose: Python interpreter for figures, forecast checks, research scripts, and supplementary catalog generation
pin: 3.14.11
constraint: null
observed: 3.14.11
platforms:
- linux-x86_64
- macos-aarch64
source: Install Python 3.14 from the upstream distribution, uv, or a platform package manager.
version_check:
- python3
- --version
resources: []
```

### 2.16 SW-16 uv

```yaml software
id: SW-16
tool: uv
role: development-tool
purpose: Locked Python virtual-environment and hash-verified package resolver in `check-full` and `supplementary/`
pin: null
constraint: null
observed: 0.14.0
platforms:
- linux-x86_64
- macos-aarch64
source: Install uv from the upstream distribution or a platform package manager.
version_check:
- uv
- --version
resources: []
```

### 2.17 SW-17 openpyxl

```yaml software
id: SW-17
tool: openpyxl
role: development-tool
purpose: Excel `.xlsx` workbook writer and reader for `supplementary/build_supplementary.py` (stdlib XML serializer)
pin: 3.1.5
constraint: null
observed: 3.1.5
platforms:
- linux-x86_64
- macos-aarch64
source: Install from `supplementary/requirements.lock` with `--require-hashes`.
resources: []
```

### 2.18 SW-18 osv-scanner

```yaml software
id: SW-18
tool: osv-scanner
role: development-tool
purpose: Vulnerability and license audit of `programs/python/uv.lock` in `check-full`
pin: null
constraint: null
observed: 2.8.1
platforms:
- linux-x86_64
- macos-aarch64
source: Install osv-scanner from the upstream distribution or a platform package manager.
version_check:
- osv-scanner
- --version
resources: []
```

### 2.19 SW-19 poppler

```yaml software
id: SW-19
tool: poppler
role: development-tool
purpose: Extract layout-preserving PDF text and metadata (`pdftotext`, `pdfinfo`) in `test_layout_and_public_pages.py`
pin: null
constraint: null
observed: 26.12.0
platforms:
- linux-x86_64
- macos-aarch64
source: Install Poppler utilities (`poppler` or `poppler-utils`) from a platform package manager.
version_check:
- pdftotext
- -v
resources: []
```

### 2.20 SW-20 torch

```yaml software
id: SW-20
tool: torch
role: development-tool
purpose: Optional PyTorch CPU replay of the untrained arrays in `paper/figures/inputs/atlas-starts.npz`; not needed for rendering or testing the field guide
pin: 2.16.0
constraint: null
observed: 2.16.0
platforms:
- macos-aarch64
source: Install the PyTorch wheel in a separate Python 3.14.11 environment only for the optional `build_atlas.py --export-starts` step.
version_check:
- python3.14
- -c
- import torch; print(torch.__version__)
resources: []
```
