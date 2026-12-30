---
title: "PoW Security Models attributions"
document_type: "reference-index"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models attributions

This index records the license of PoW Security Models and the attributions of adapted or vendored third-party material, as rules `ENG-008` and `ENG-009` of the engineering standard require.

## 1. Project license

Two licenses apply to the project-authored material, and [NOTICE](../NOTICE.md) carries the copyright notice:

- Software, configuration, and schemas are licensed under the MIT License, as [LICENSE](../LICENSE.md) states.
- The manuscript and the project-authored figures under [paper](../paper/README.md) are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (`CC-BY-4.0`).

## 2. Third-party material

Table 1 lists the third-party files that the repository vendors: those of the February 2026 study in [paper-v1](../legacy/paper-v1/README.md), those of the current [paper](../paper/README.md), and one table of numbers in the Rust sources. These files keep their own licenses.

**Table 1.** Vendored third-party files. `Files` names the copies, `Origin and version` the source, and `License, notice, and changes` the terms and what this project changed.

| Files | Origin and version | License, notice, and changes |
|---|---|---|
| `legacy/paper-v1/arxiv.sty`, `paper/arxiv.sty` | [arxiv-style](https://github.com/kourgeorge/arxiv-style) by George Kour, through `quarto-arxiv` `0.2.3` | MIT, Copyright (c) 2020 George Kour; font block changed in `paper/` only |
| `legacy/paper-v1/orcidlink.sty`, `paper/orcidlink.sty` | [orcidlink](https://ctan.org/pkg/orcidlink) by Leo C. Stein, `v1.0.4` (2021/06/11) | LPPL 1.3 or later, Copyright (C) 2020 Leo C. Stein; unchanged |
| `legacy/paper-v1/_extensions/arxiv/`, `paper/_extensions/arxiv/` | [quarto-arxiv](https://github.com/mikemahoney218/quarto-arxiv) by Mike Mahoney, `0.2.3` | MIT, Copyright (c) 2022 Mike Mahoney; `paper/` copy changed as listed below |
| `programs/rust/powsec-core/src/sobol_direction_numbers.rs` | [Direction numbers](https://web.maths.unsw.edu.au/~fkuo/sobol/) `new-joe-kuo-6.21201` by Stephen Joe and Frances Y. Kuo | BSD 3-clause, Listing 1; first 64 dimensions converted to 32-bit arrays |

Apart from trailing blanks, the frozen copy of the Quarto extension matches its source, and the current copy was changed in these files:

- `_extension.yml` for fonts and keywords
- `arxiv.sty` for fonts
- `partials/before-body.tex` for keywords and the table of contents

Each extension folder also holds copies of `arxiv.sty` and `orcidlink.sty`, whose authors and licenses are those of the first two rows of Table 1.

The two MIT-licensed sources are used under the permission notice that [LICENSE](../LICENSE.md) reproduces, with their own copyright lines from Table 1. Listing 1 holds the notice that must stay with every copy of the direction numbers.

```text
Copyright (c) 2008, Frances Y. Kuo and Stephen Joe
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.

    * Redistributions in binary form must reproduce the above copyright
      notice, this list of conditions and the following disclaimer in the
      documentation and/or other materials provided with the distribution.

    * Neither the names of the copyright holders nor the names of the
      University of New South Wales and the University of Waikato
      and its contributors may be used to endorse or promote products derived
      from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS ``AS IS'' AND ANY
EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDERS BE LIABLE FOR ANY
DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

**Listing 1.** License of the Sobol direction numbers by Frances Y. Kuo and Stephen Joe.
