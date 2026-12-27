---
title: "Phoneme recognition using time-delay neural networks"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "waibel-1989-time-delay-neural-networks"
---
# Phoneme recognition using time-delay neural networks

This record registers and evaluates *Phoneme recognition using time-delay neural networks* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Waibel, A., Hanazawa, T., Hinton, G., Shikano, K., & Lang, K. J. (1989). *Phoneme recognition using time-delay neural networks*. IEEE Transactions on Acoustics, Speech, and Signal Processing, *37*(3), 328-339. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1109/29.21701).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "waibel-1989-time-delay-neural-networks",
  "type": "article-journal",
  "title": "Phoneme recognition using time-delay neural networks",
  "author": [
    {
      "given": "Alex",
      "family": "Waibel"
    },
    {
      "given": "Toshiyuki",
      "family": "Hanazawa"
    },
    {
      "given": "Geoffrey",
      "family": "Hinton"
    },
    {
      "given": "Kiyohiro",
      "family": "Shikano"
    },
    {
      "given": "Kevin J.",
      "family": "Lang"
    }
  ],
  "container-title": "IEEE Transactions on Acoustics, Speech, and Signal Processing",
  "volume": "37",
  "issue": "3",
  "page": "328-339",
  "issued": {
    "date-parts": [
      [
        1989
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1109/29.21701",
  "DOI": "10.1109/29.21701"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1109/29.21701`, OpenAlex `W2117671523`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1023` characters of verbatim OpenAlex abstract text; `3011` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `24/25`, openness and reproducibility `17/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 16-19 Time-Delay Forecasting & Allocation Networks (`#fig-atlas-94`..`98`, `#fig-atlas-101`, `#fig-atlas-122`) across **M3, M5**.

Introduces Time-Delay Neural Networks (TDNNs), sharing synaptic weights across tapped delay lines so hidden units detect local temporal motifs invariantly to exact onset shifts. Specific anchor note: Anchors the entire Round 16 63-day window forecasting suite (`study-94-atlas.pdf`..`study-98-atlas.pdf`), Round 17's direct time-delay policy (`study-101-atlas.pdf`), and Round 19's plastic delay-rewiring policy (`study-122-atlas.pdf`). Source-specific methodological boundary: Translation-invariant tapped delay filters thrive on high-SNR acoustic formants whose local waveform shapes repeat across speakers, whereas financial price-window crossings exhibit near-random timing (`crossing AUC 0.499` vs `0.605` linear baseline in Round 16; `0/7` primaries passed).
