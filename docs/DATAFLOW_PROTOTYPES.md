# Data-flow and mindmap prototypes - pick one

_Created: 13-12-2026 · Last updated: 13-12-2026_

MG's verdicts on the first round («Data flow still looks 1994, propose 4 different
prototypes to choose from»):

| # | Shape | Verdict | Action |
|---|---|---|---|
| P1 | Sankey | **OUT** - GitHub: «Unable to render rich display / circular link» | dropped: the correction write-back is a cycle and sankey cannot draw cycles |
| P2 | Mindmap | easiest to understand, **but colours are bad** | kept - now 8 colour/skill variants below |
| P3 | Sequence | **disliked** | dropped |
| P4 | Flowchart, modern shapes | **best**, but labels are abbreviations and it is «not for this readme page, move outside» | full-word labels applied - the diagram now lives in [`docs/TOOLING_MANUAL.md`](TOOLING_MANUAL.md) § Data flow, not in the README |

The README no longer carries a data-flow diagram; the manual's ASCII block was replaced
by the improved mermaid.

## P2 - eight ways to draw the same mindmap

Same content everywhere: COLOGNE → Inputs / Tools / Outputs / Lanes. What differs is
how much colour control you get and where the result renders.

| # | Way | Renders in | Colour control | Sample |
|---|---|---|---|---|
| M1 | Mermaid mindmap, native | GitHub README | **none** - GitHub's own theme only; `%%{init}%%` is ignored | inline below |
| M2 | Mermaid mindmap + emoji | GitHub README | emoji only (they survive theming) | inline below |
| M3 | Mermaid flowchart + `classDef` | GitHub README | **full palette** - the fix for «colours are bad» | inline below |
| M4 | Graphviz `twopi`, radial SVG | anywhere (committed image) | full palette, light+dark | [`mindmap_twopi.svg`](../figures/prototypes/mindmap_twopi.svg) |
| M5 | Graphviz `dot`, tree SVG | anywhere | full palette | [`mindmap_dot.svg`](../figures/prototypes/mindmap_dot.svg) |
| M6 | ASCII tree | anywhere, even plain text | none | inline below |
| M7 | markmap, interactive HTML | docs site / local browser | via CSS | [`mindmap_markmap.html`](../figures/prototypes/mindmap_markmap.html) |
| M8 | HTML/CSS collapsible tree | docs site / local browser | via CSS | [`mindmap_html_tree.html`](../figures/prototypes/mindmap_html_tree.html) |

My recommendation: **M3 for the README** (native, zero assets, and the only mermaid
shape where the palette is yours), **M4 for the manual** (radial reads like a mind).
M7/M8 are the interactive options if this ever moves to a docs site.

### M1 - Mermaid mindmap, native

```mermaid
mindmap
  root((COLOGNE))
    Inputs
      csl-orig digitizations
      XML built by pywork
      Local XML mirror
    Tools
      Character and tag census
      Markdown and Babylon exports
      Correction engine
      Transliteration tables
      Cleanup classifier
    Outputs
      Census reports
      Hugo Markdown
      Babylon files
      Cleanup proposals
      Website displays
    Lanes
      Corrections write back
      Live site
      Governance loop
```

### M2 - Mermaid mindmap + emoji

```mermaid
mindmap
  root((COLOGNE))
    📥 Inputs
      csl-orig digitizations
      XML built by pywork
      Local XML mirror
    🛠 Tools
      Character and tag census
      Markdown and Babylon exports
      Correction engine
      Transliteration tables
      Cleanup classifier
    📤 Outputs
      Census reports
      Hugo Markdown
      Babylon files
      Cleanup proposals
      Website displays
    🚦 Lanes
      Corrections write back
      Live site
      Governance loop
```

### M3 - Mermaid flowchart + classDef

```mermaid
flowchart LR
    R((COLOGNE))
    R --> I[Inputs]
    R --> T[Tools]
    R --> O[Outputs]
    R --> L[Lanes]
    I --> I1[csl-orig digitizations]
    I --> I2[XML built by pywork]
    I --> I3[Local XML mirror]
    T --> T1[Character and tag census]
    T --> T2[Markdown and Babylon exports]
    T --> T3[Correction engine]
    T --> T4[Transliteration tables]
    T --> T5[Cleanup classifier]
    O --> O1[Census reports]
    O --> O2[Hugo Markdown]
    O --> O3[Babylon files]
    O --> O4[Cleanup proposals]
    O --> O5[Website displays]
    L --> L1[Corrections write back]
    L --> L2[Live site]
    L --> L3[Governance loop]
    classDef root fill:#1f2328,stroke:#1f2328,color:#ffffff
    classDef branch fill:#ddf4ff,stroke:#54aeff,color:#1f2328
    classDef leaf fill:#f6f8fa,stroke:#d0d7de,color:#1f2328
    class R root
    class I,T,O,L branch
    class I1,I2,I3,T1,T2,T3,T4,T5,O1,O2,O3,O4,O5,L1,L2,L3 leaf
```

### M6 - ASCII tree

```
COLOGNE
├── Inputs
│   ├── csl-orig digitizations
│   ├── XML built by pywork
│   └── Local XML mirror
├── Tools
│   ├── Character and tag census
│   ├── Markdown and Babylon exports
│   ├── Correction engine
│   ├── Transliteration tables
│   └── Cleanup classifier
├── Outputs
│   ├── Census reports
│   ├── Hugo Markdown
│   ├── Babylon files
│   ├── Cleanup proposals
│   └── Website displays
└── Lanes
    ├── Corrections write back
    ├── Live site
    └── Governance loop
```

---

_Dr. Mārcis Gasūns_
