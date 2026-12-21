---
title: "PoW Security Models follow-up study figures changelog"
document_type: "changelog"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-21"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models follow-up study figures changelog

This changelog records intentional changes in `paper/figures` and their consequences.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Added the four canonical SHA-256-sealed vector SVGs emitted by `powsec-cli backtest` (`fig1-hindcast-trajectories.svg`, `fig2-table3-scorecard-comparison.svg`, `fig3-engine-shapley-attribution.svg`, `fig4-early-warning-timeline.svg`) and rendered their vector PDF counterparts via `rsvg-convert` for standalone XeLaTeX/arXiv compilation.
