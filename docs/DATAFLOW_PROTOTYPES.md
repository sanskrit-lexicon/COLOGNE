# Data-flow prototypes - pick one

_Created: 13-12-2026 · Last updated: 13-12-2026_

The README's data-flow figure is a mermaid port of the operator manual's ASCII flow.
MG: «Data flow still looks 1994, propose 4 different prototypes to choose from».
This file carries four deliberately different shapes of the SAME content; pick one
(the number is enough) and it replaces the current `flowchart TD` in the README, then
this file is deleted.

All four render on GitHub's mermaid; the support column says how confident that is.

| # | Shape | Shows the write-back edge | GitHub support |
|---|---|---|---|
| P1 | Sankey | as a flow back into `csl-orig` | untested - sankey is newer |
| P2 | Mindmap | no (hierarchy only) | likely |
| P3 | Sequence | yes, as a return message | yes - long-established |
| P4 | Flowchart, modern shapes | yes, as a thick edge | yes |

## P1 - Sankey

Widths are **structural**: each edge weighs 1, a tool writing two artifacts weighs 2.
No measured volumes are claimed - the diagram shows what flows where, not how much.

```mermaid
sankey-beta

csl-orig digitizations,eascii census,1
csl-orig digitizations,xmltag census,1
csl-orig digitizations,updateByLine correction engine,1
pywork XML,makemd Markdown export,1
local XML mirror,stardict Babylon export,1
eascii census,census reports,2
xmltag census,census reports,2
makemd Markdown export,Hugo site feed,1
stardict Babylon export,StarDict toolchain,1
updateByLine correction engine,csl-orig digitizations,1
iast transcoder tables,website displays,1
cleanup taxonomy,docs/cleanup human loop,1
```

## P2 - Mindmap

Hierarchy instead of arrows: good for "what is in this repo", bad for direction -
the write-back into `csl-orig` can only be stated as a leaf, not drawn.

```mermaid
mindmap
  root((COLOGNE))
    Inputs - sibling trees
      csl-orig digitizations
      pywork XML
      local XML mirror
    Tools
      eascii census
      xmltag census
      makemd export
      stardict export
      updateByLine corrections
      iast transcoder
      cleanup taxonomy
    Outputs
      eadata and easummary
      xmltag reports
      Hugo Markdown
      Babylon files
      docs cleanup
      website displays
    Lanes
      corrections write BACK to csl-orig
      live site
      governance - human decision loop
```

## P3 - Sequence

The order of operations, which no other shape shows; the write-back is a return
message, so the mutating step is explicit.

```mermaid
sequenceDiagram
    autonumber
    participant T as sibling trees
    participant C as COLOGNE tools
    participant O as outputs
    participant S as csl-orig
    participant W as website
    T->>C: digitizations, pywork XML, local mirror
    C->>O: char and tag census reports
    C->>O: Markdown and Babylon exports
    C->>S: copy_orig.sh writes corrected files back
    C->>W: transcoder tables via install_local.sh
    C->>O: cleanup taxonomy proposals
    Note over O: human_decision loop - nothing moves until a human decides
```

## P4 - Flowchart, modern shapes

No boxes-in-boxes: stadium inputs, hexagon tools, cylinder data stores, a thick edge
for the one mutating write-back and a dashed edge for the governance loop.

```mermaid
flowchart TD
    ORIG([csl-orig digitizations])
    PYW([pywork XML])
    LOCAL([local XML mirror])
    EA{{eascii census}}
    TAG{{xmltag census}}
    MD{{makemd export}}
    STAR{{stardict export}}
    UBL{{updateByLine}}
    TRANS{{iast transcoder}}
    TX{{cleanup taxonomy}}
    EAD[(eadata + easummary)]
    TAGO[(xmltag reports)]
    MDO[(Hugo Markdown)]
    BAB[(Babylon files)]
    CLEAN[(docs/cleanup)]
    SITE[(website displays)]
    ORIG ==> EA
    ORIG ==> TAG
    ORIG ==> UBL
    PYW --> MD
    LOCAL --> STAR
    EA --> EAD
    TAG --> TAGO
    MD --> MDO
    STAR --> BAB
    UBL == copy_orig.sh writes back ==> ORIG
    TRANS --> SITE
    TX -. human_decision loop .-> CLEAN
    classDef input fill:#ddf4ff,stroke:#54aeff,color:#1f2328
    classDef tool fill:#dafbe1,stroke:#4ac26b,color:#1f2328
    classDef store fill:#fff8c5,stroke:#d4a72c,color:#1f2328
    class ORIG,PYW,LOCAL input
    class EA,TAG,MD,STAR,UBL,TRANS,TX tool
    class EAD,TAGO,MDO,BAB,CLEAN,SITE store
```

---

_Dr. Mārcis Gasūns_
