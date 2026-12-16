# Contributing to LayherSnap

[English](CONTRIBUTING.md) · [Català](CONTRIBUTING.ca.md)

We welcome part requests, CAD blocks, documentation, tests, and improvements to the AutoLISP commands.

## Request a component

Open an issue with the component family, reference (if available), nominal dimensions in millimetres, and intended insertion point or connections.

## Add a block

1. Fork the repository and create a branch.
2. Make sure you have the right to publish and license every file you submit under this project's MIT license.
3. Work in millimetres, with a meaningful base point and unit scaling. Avoid external dependencies and nested blocks.
4. Add a unique block and matching specification using the [block data format](docs/block-format.md). Reference-only geometry must not claim validated connections.
5. In AutoCAD, check the base point, orientation and markers, then test `LYLOAD`, `INSERT`, `LYREFRESH` and `LYBOM`.
6. Run `python3 tools/check_library.py` and open a pull request. Include the AutoCAD version, platform, what you tested and known limitations.

Contributions are welcome in English and Catalan. Keep interactions constructive and respectful.
