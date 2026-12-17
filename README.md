# LayherSnap — AutoCAD scaffolding block library

[English](README.md) · [Català](docs/README.ca.md) · [Contribute / Col·labora](CONTRIBUTING.md)

LayherSnap is an independent community project for working with modular scaffolding in AutoCAD, including Layher Allround workflows. It provides reusable 3D CAD blocks, AutoLISP commands for placing and connecting them, and a materials inventory.

**Help build the library!** Missing a standard, ledger, diagonal, platform or accessory? Open a [component request](https://github.com/Jordi-14/layher-autocad-library/issues/new?template=component_request.md) or submit a pull request.

## v0.5.0 — Reversible detail levels

Run `LYDETAIL` → `Light`, `Detailed`, or `Mesh`. It redefines only recognized, unchanged library block definitions in the current drawing; all INSERT identities, transforms, part codes, ports and existing node markers remain untouched. New blocks follow the drawing's mode. The choice is stored per drawing; a new drawing starts in Light. The Status option reports the current mode. Run REGEN separately if needed.

- **Light**: one analytic thick-circle cylindrical surface per standard, one per rosette, one per ledger/diagonal/tube, plus simple accessory/deck envelopes. Spigots and connection-head detail are omitted visually, not from the port metadata.
- **Detailed**: original nominal envelope, fittings, profiles, spigots and caps. Cylindrical walls become analytic thick circles; original planar cap faces and box geometry are retained. The nominal catalogue changes from 12,674 mesh entities to 8,512 drawing entities (not a measured rendering-time improvement).
- **Mesh**: the exact previous v0.4.0 mesh geometry. Use it if you need the earlier visual representation.

Thick circles represent uncapped cylindrical *surfaces*, not ACIS solids. In Detailed mode the original polygonal caps remain, so tiny rim differences from the old tessellation are intentional. The switch leaves legacy, private, customized, xref and unknown blocks untouched; it never replaces arbitrary drawing objects. Back up your work before testing; runtime testing on AutoCAD Mac is still pending. No new structural or manufacturing validation.

## v0.4.0 — Stage-specific EV and U components

19 independently generated schematic layout blocks: five EV transoms, eight reinforced/bridging U-ledgers, four EV deck bay envelopes, one swivelling jack, and one double coupler. 126 definitions total. The exact horizontal connection centers match the corresponding modular grid; Tab selects a specific profile and F saves a favorite. Ordinary ledgers remain the default. Reference accessories and decks have no inferred snap ports. Distinct catalog products are not asserted mechanically interchangeable. No third-party model geometry is included.

## v0.3.3 — Layer creation on AutoCAD for Mac

Fixed missing DXF subclass markers when creating new layers. Verified on AutoCAD 2026 for Mac: LYINIT creates the required layers and initializes node snaps. Existing layers and catalog geometry remain unchanged. Reload the updated LayherSnap.lsp in your current 0.3.2 folder.

## v0.3.2 — Exact grid dimensions and separate bay families

Rounded catalogue labels (e.g. 2.07 m) no longer define the connection geometry. System bay centres are 732, 1036, 1088, 1286, 1400, 1572, 2072, 2572 and 3072 mm. The separate metric series includes 500, 1000, 1500, 2000, 2500 and 3000 mm. Standard heights and 500 mm rosette intervals are unchanged. Six plan braces use explicit bay pairs.

**Upgrade:** install this release in a new folder (do not overwrite another edition), APPLOAD the LSP, run LYSETROOT and confirm LYINFO. Corrected part/block names change (`MOD-H-2070` → `MOD-H-2072`, etc.). Existing rounded blocks are recognized as LEGACY and flagged by LYCHECK; they are never automatically redefined or scaled. Replace and reposition legacy instances on the corrected grid, then run LYREFRESH. Do not mix editions.

**Stage preset:** `LYDEFAULT` → `EV104` saves the SYSTEM grid and nine favorites: 1 and 1.5 m schematic standards without spigot, 2 and 4 m with spigot, 2072 ledger, 2072 × 1000/1500/2000 vertical diagonals, and 2072 × 2072 plan brace. `LYDEFAULT` → `METRIC`, `SYSTEM` or `BOTH` saves the grid filter. Favorites do not force one length across a family.

Dimensions are layout connection-centre spacings, not exact manufacturing dimensions: head fittings, tubes, deck envelopes and spigots remain simplified. See [dimension sources](docs/DIMENSIONS.ca.md).

## v0.3.1 — AutoCAD Mac connection fix

Normal block references are recognized when AutoCAD reports zero row/column counts (DXF groups 70/71). Arrays and non-unit scaling remain rejected. The picker exits immediately when a compatible marker does not exist, and layer preparation stops with a clear message if it fails. `LYINFO` now reports the version. Run `LYREFRESH` on an existing drawing after loading 0.3.1. Do not load multiple editions of LayherSnap in the same drawing.

## Getting started

1. Download the [ZIP](https://github.com/Jordi-14/layher-autocad-library/archive/refs/heads/main.zip) and extract it to a folder.
2. Open a new AutoCAD drawing in model space. Use millimetres (INSUNITS = 4).
3. Run `APPLOAD` and select `LayherSnap.lsp` from the extracted folder. Use AutoCAD's trusted-file settings as appropriate.
4. Run `LYSETROOT` and choose the same `LayherSnap.lsp` file to configure the block folder.
5. Run `LYINIT`. Use `LYLIST` to see the available parts and `LYHELP` for commands.
6. When you finish, run `LYSNAPRESTORE` to restore your previous snap settings.

All command names are in English. Use `LYLANG` to switch the prompts and messages between English (default) and Catalan.

## Draw like LINE: `LYLINE`

1. Choose a **parallel** plan, elevation or isometric view (use isometric for all three axes).
2. Run `LYLINE` and pick the first point. Normal point entry and object snaps apply to that point.
3. Move the cursor towards the next point. A green centreline and target show the nearest valid endpoint; smaller meshes also show a temporary cyan wireframe. The selected part code and length appear in the command line.
4. Click to insert the actual, unscaled block. The snapped endpoint becomes the next starting point, so you can keep drawing.
5. Press Enter or Esc to finish.

The grid is built around the starting point using the available catalog dimensions, the horizontal direction of UCS X and world vertical. Ledgers follow the grid axes; vertical diagonals follow the vertical planes along those axes. The cursor is compared against the projected endpoints, so a nearly matching position selects an existing part, never a custom-length bar. Demonstration-only `DEMO-` parts are excluded from this command.

| Key during LYLINE | Action |
| --- | --- |
| A | Automatic: standards, ledgers and available diagonals |
| H | Horizontal ledgers |
| V | Vertical standards |
| D | Vertical diagonals |
| P | Plan diagonals if the library contains a matching part |
| E / M / B | Switch grid for this chain: SYSTEM / METRIC / BOTH |
| Tab | Cycle part references with the same exact endpoint |
| F | Save the current reference as favorite for this family and size |
| Enter / Esc | Finish |

A top view cannot distinguish elevation changes. Use an isometric or elevation view for verticals and vertical diagonals; use a WCS-aligned grid or rotate UCS around vertical for a different plan direction. Plan diagonals are only offered if an existing catalog plan diagonal matches two orthogonal ledger spans. The public catalog includes six plan-brace module pairs. Tubes and other accessories remain separate commands. This is a geometric placement tool, not a check of physical connection or assembly feasibility.

### Set your preferred parts

When several parts have the same valid endpoint, press **Tab** to select the one you want, then press **F** to save it as the default. Next time you draw that size, your favorite appears first. Each family and size has its own preference (for diagonals, both span and rise). Preferences persist in your local AutoCAD settings; they do not change the catalog or other users' defaults.

Run `LYDEFAULT` to view saved favorites and set one by exact part code. Enter `-CODE` to reset the preference for that part's size, or press Enter to exit. You can still use Tab to choose another variant whenever you like.

## CAD block catalog — 126 definitions

Browse the [catalog CSV](CAD/catalog.csv) for 120 nominal CAD layout models and their dimensions. Six additional `DEMO-` blocks remain available for testing.

| Family | Nominal models |
| --- | ---: |
| Vertical standards (with/without schematic spigot) | 14 |
| O-ledgers | 15 |
| Event transoms | 5 |
| U-ledgers / bridging ledgers | 8 |
| Diagonals | 26 |
| Plan braces | 6 |
| Tubes | 8 |
| Decks | 21 |
| Event decks | 4 |
| Toe boards | 7 |
| Starter collar | 1 |
| Base jack envelopes | 4 |
| Couplers | 1 |
| **Total nominal blocks** | **120** |

Open [LayherSnap-Nominal-Catalog.dxf](CAD/LayherSnap-Nominal-Catalog.dxf) to browse the named 3D block definitions, or [LayherSnap-Connection-Demo.dxf](CAD/LayherSnap-Connection-Demo.dxf) to inspect a geometric connection example. The drawings use millimetre geometry; set INSUNITS to 4 after opening an R12 DXF. You can use native INSERT, WBLOCK and DesignCenter/Tool Palettes where supported.

The `MOD-` identifiers describe nominal dimensions, not manufacturer part numbers or product availability. The simplified 3D faces are for CAD layout only; component profiles, spigots and connection envelopes are approximate and the individual variants and connection footprints must be verified before any practical use.

## Try it

Use `LYFIND` to search by code or description. To try the original six demonstration blocks:

- Run `LYSTANDARD` and enter `DEMO-V`. Choose Base, then place the first standard at 0,0,0.
- Repeat for a second standard at 1000,0,0.
- Run `LYLEDGER` and select one connection marker on each standard at the same height.
- Run `LYDIAGONAL` and select two connection markers with a 500 mm difference in height.
- Run `LYBOM` to count the inserted blocks and optionally export a CSV.

You can also load a definition using `LYLOAD` and insert it using AutoCAD's native `INSERT` command. Run `LYREFRESH` after moving, copying, rotating or deleting blocks.

## Commands

| Command | Purpose |
| --- | --- |
| `LYLINE` | Draw a chain of catalog-constrained parts with a live snap preview |
| `LYDEFAULT` | View, set or reset default references by family and size |
| `LYSETROOT` | Select the library folder |
| `LYLANG` | Choose English or Catalan |
| `LYINFO`, `LYLIST`, `LYHELP`, `LYFIND` | Library information, part list, help and search |
| `LYINIT`, `LYSNAPRESTORE` | Enable and restore drawing snap settings |
| `LYLOAD`, `LYPART` | Load a block definition or insert an accessory |
| `LYBASE`, `LYSTANDARD` | Place a collar or vertical standard |
| `LYLEDGER`, `LYDIAGONAL`, `LYTUBE` | Place a ledger, diagonal or fixed-length tube |
| `LYCOPY`, `LYREFRESH` | Copy blocks and rebuild connection markers |
| `LYNODESON`, `LYNODESOFF` | Show or hide connection markers |
| `LYGUIDESON`, `LYGUIDESOFF` | Show or hide external guide markers |
| `LYCHECK`, `LYBOM` | Geometric review and materials inventory |

## Contributing

This library is designed to grow with community contributions. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [block data format](docs/block-format.md) to add your own shareable CAD blocks, fix issues or improve the code. Contributions in English and Catalan are welcome.

## Project status

The portable community edition uses native AutoLISP and has undergone static file checks. The LYLINE geometry kernel has passed independent checks. Interactive testing on AutoCAD for macOS and Windows, including pointer tracking and wireframe previews, is still needed. Geometry and connection checks are for CAD layout and visualization only, not structural design, load calculations, safe assembly or purchasing certification. Consult the current manufacturer documentation and qualified technical personnel for those purposes.

Independent community project, not affiliated with or endorsed by Layher or Autodesk. Published under the [MIT license](LICENSE).
