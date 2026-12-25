---
title: "Milestone M3 showcase assets changelog"
document_type: "changelog"
status: "current"
version: "0.6.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-25"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Milestone M3 showcase assets changelog

This changelog records additions and updates to milestone M3 showcase assets.

## CHG-20261225-004

```yaml
id: "CHG-20261225-004"
date: "2026-12-25"
author: "Ingo Giebel"
category: "release"
scope:
  - "../M3.html"
breaking: false
```

Promotes [M3](../M3.html) from `draft` to `accepted` bound to reviewed revision `2071fa255fde02072ea629f71e33d463006f8831` upon formal design-authority acceptance for release `v2.1.0`.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "../M3.html"
breaking: false
```

Corrects the printed February 17 fee-rate (`1.4562` sat/vB) and stored-data fee-share (`0.084108`) benchmark controls in [M3](../M3.html) so all seven printed controls match the frozen `2026-02-17` data and reproduce the scorecard RMSEs (`0.67` and `0.039`).

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "../M3.html"
breaking: false
```

Clarifies the `7/1/3` simple-benchmark controls, `15`-section Appendix A textbook count, and ten-architecture Round 12 summary in [M3](../M3.html), and rebinds it to candidate revision `2071fa255fde02072ea629f71e33d463006f8831`.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "../M3.html"
breaking: false
```

Rebinds the draft [M3](../M3.html) showcase to candidate revision `747811c23d0b61eceeed4a294a81069d43e2f88e` (`788` Rust passes, `68` Python passes, `"final production source tree"` mutation wording, `248` edited-test kills re-run and caught, `r2` fresh-clone replay, and provisional `M5`–`M8` follow-up context).

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "../M3.html"
breaking: false
```

Regenerates the inline figure sources of the draft [M3](../M3.html) page from the `2.1.0` canonical replay (report seals `f500c8f86637`, `5083e455cf1b`, `7b3ccdfee0bf`) and corrects the Figure 1 panel description: a median band for active network hashrate only, and single point estimates (not pathwise medians) for equilibrium hashprice and fee revenue per block.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
breaking: false
```

Record the inline SVG sources for the M3 draft. The standalone page needs no external images.
