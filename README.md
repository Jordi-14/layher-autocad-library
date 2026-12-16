# LayherSnap — AutoCAD scaffolding block library

[English](README.md) · [Català](docs/README.ca.md) · [Contribute / Col·labora](CONTRIBUTING.md)

LayherSnap is an independent community project for working with modular scaffolding in AutoCAD, including Layher Allround workflows. It provides reusable 3D CAD blocks, AutoLISP commands for placing and connecting them, and a materials inventory.

**Help build the library!** Missing a standard, ledger, diagonal, platform or accessory? Open a [component request](https://github.com/Jordi-14/layher-autocad-library/issues/new?template=component_request.md) or submit a pull request.

## Getting started

1. Download the [ZIP](https://github.com/Jordi-14/layher-autocad-library/archive/refs/heads/main.zip) and extract it to a folder.
2. Open a new AutoCAD drawing in model space. Use millimetres (INSUNITS = 4).
3. Run `APPLOAD` and select `LayherSnap.lsp` from the extracted folder. Use AutoCAD's trusted-file settings as appropriate.
4. Run `LYSETROOT` and choose the same `LayherSnap.lsp` file to configure the block folder.
5. Run `LYINIT`. Use `LYLIST` to see the available parts and `LYHELP` for commands.
6. When you finish, run `LYSNAPRESTORE` to restore your previous snap settings.

The default command language is English. Use `LYLANG` to switch between English and Catalan.

## Try it

The initial community edition contains six simplified demonstration blocks: collar, vertical standard, ledger, diagonal, tube and reference platform. Their identifiers begin with `DEMO-`; they are not manufacturer references or dimensionally certified product models.

- Run `LYMUNTANT` and accept `DEMO-V`. Choose Base, then place the first standard at 0,0,0.
- Repeat for a second standard at 1000,0,0.
- Run `LYTRAV` and select one connection marker on each standard at the same height.
- Run `LYDIAG` and select two connection markers with a 500 mm difference in height.
- Run `LYBOM` to count the inserted blocks and optionally export a CSV.

You can also load a definition using `LYLOAD` and insert it using AutoCAD's native `INSERT` command. Run `LYREFRESH` after moving, copying, rotating or deleting blocks.

## Commands

| Command | Purpose |
| --- | --- |
| `LYSETROOT` | Select the library folder |
| `LYLANG` | Choose English or Catalan |
| `LYINFO`, `LYLIST`, `LYHELP` | Library information, part list and help |
| `LYINIT`, `LYSNAPRESTORE` | Enable and restore drawing snap settings |
| `LYLOAD`, `LYPEC` | Load a block definition or insert an accessory |
| `LYBASE`, `LYMUNTANT` | Place a collar or vertical standard |
| `LYTRAV`, `LYDIAG`, `LYTUB` | Place a ledger, diagonal or fixed-length tube |
| `LYCOPIA`, `LYREFRESH` | Copy blocks and rebuild connection markers |
| `LYNODESON`, `LYNODESOFF` | Show or hide connection markers |
| `LYGUIDESON`, `LYGUIDESOFF` | Show or hide external guide markers |
| `LYCHECK`, `LYBOM` | Geometric review and materials inventory |

## Contributing

This library is designed to grow with community contributions. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [block data format](docs/block-format.md) to add your own shareable CAD blocks, fix issues or improve the code. Contributions in English and Catalan are welcome.

## Project status

The portable community edition uses native AutoLISP and has undergone static file checks. Interactive testing on AutoCAD for macOS and Windows is still needed. Geometry and connection checks are for CAD layout and visualization only, not structural design, load calculations, safe assembly or purchasing certification. Consult the current manufacturer documentation and qualified technical personnel for those purposes.

Independent community project, not affiliated with or endorsed by Layher or Autodesk. Published under the [MIT license](LICENSE).
