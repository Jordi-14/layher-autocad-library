# Changelog

## 0.5.1
- Add four catalogue-confirmed 1036 mm vertical diagonal layout models (500, 1000, 1500 and 2000 mm rise; catalogue 2680/104–2683/104).
- Default vertical selection uses nominal standard length, with its top rosette aligned to the upper grid point (+100 mm origin offset); R forces rosette placement, S forces physical-end stacking, C selects the existing 100 mm ROS-to-TOP collar. A/V automatically stack at actual ends.
- Full-length vertical and collar wireframe previews and same-column nominal shaft overlap guard.
- LYLINE directly picks visible canonical INSERT ports when markers are hidden; F supports free and typed starts.
- Live lightweight tube-and-rosette 3D wireframe in all detail modes, without temporary CAD entities.
- Exact compatible node targeting, including rotated ledgers; no scaling and duplicate endpoint pairs rejected.
- Spatial row index, projected candidate cache, block-owned local POINT markers, and no whole-drawing LYREFRESH at end of chain.
- Separate native layer initialization and visibility changes from interactive commands; read-only preflight requires LYINIT if needed.
- Offline kernel and catalog tests pass; AutoCAD Mac layer-palette regression reproduced in the initial candidate; layer initialization/visibility and basic interactive drawing succeeded separately; nominal vertical stacking, linked-node migration and half-width diagonal geometry pass offline tests; the revised candidate was accepted by the user after hands-on AutoCAD testing.

## 0.5.0
- New LYDETAIL drawing-specific Light / Detailed / Mesh switch.
- Light analytic extrusions, simplified envelopes; exact snap port metadata retained.
- Detailed replaces cylindrical wall facets with native thick circles, retaining original caps and rectangular profiles.
- Original Mesh geometry retained; noncanonical and legacy definitions left untouched.
- Offline geometry and catalogue validation; interactive AutoCAD verification pending.

## v0.4.0 — Event and U-profile stage components
- Add 19 independently generated nominal layout models, bringing the library to 126 definitions.
- Preserve exact modular endpoints; Tab selects distinct O, EV and U profiles. Reference-only decks and accessories have no guessed connection markers.
- Add source notes and regression coverage. No imported model geometry or project-specific files are included.

## 0.3.3

- Fix native layer creation on AutoCAD 2026 for Mac by including the symbol-table and layer-table DXF subclasses and verifying the resulting table record. Verified LYINIT on a drawing initially containing only layer 0. Preserve existing layers. No catalog geometry changes.

## 0.3.2

- Correct nominal connection spacings to exact modular dimensions; add separate metric ledger series and documented EV100/EV104 vertical and plan-brace layouts. 101 schematic nominal models + 6 demo models.
- `LYDEFAULT` supports EV104 stage favorites and persistent SYSTEM/METRIC/BOTH grids; `LYLINE` allows E/M/B overrides per chain. Plan diagonals require explicit compatible bay pairs.
- Tighten geometric connection tolerance to 0.1 mm while retaining a 3 mm cursor-pick tolerance. Old rounded blocks are recognized and flagged without redefining their geometry; no automatic migration or scaling.
- Rebuild unique connection markers after a completed LYLINE chain.
- Update generated CSV/DXF/LYB files and regression tests (exact grid, legacy, non-overlapping family filters, plan-brace pairs, profile, and 16-block cube). Interactive AutoCAD testing remains required.

## 0.3.1

- Fix standard AutoCAD 2026 for Mac `INSERT` references reporting DXF row/column counts of zero. Accept absent, zero or one; reject actual arrays and non-unit scales.
- Return before requesting a point if there are no compatible ports. Check layer preparation and only report successful standard, ledger and diagonal insertion when a block was created.
- Add version to `LYINFO` and the load banner.
- Regression: 0/0, 0/1, 1/0, 1/1 and absent fields, invalid arrays/scales, unit mirrors, 16-block nominal cube with 28 unique marker coordinates, and all 16 ledger endpoint and four standard support matches. Existing LYLINE geometry tests and the 80-block catalog checks remain unchanged.
- No new geometry, dimensions, product references or changes to the LYLINE interaction model. Interactive graphics and Mac/Windows application testing are still required; no structural certification.
