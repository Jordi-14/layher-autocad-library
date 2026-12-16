# Changelog

## 0.3.1

- Fix standard AutoCAD 2026 for Mac `INSERT` references reporting DXF row/column counts of zero. Accept absent, zero or one; reject actual arrays and non-unit scales.
- Return before requesting a point if there are no compatible ports. Check layer preparation and only report successful standard, ledger and diagonal insertion when a block was created.
- Add version to `LYINFO` and the load banner.
- Regression: 0/0, 0/1, 1/0, 1/1 and absent fields, invalid arrays/scales, unit mirrors, 16-block nominal cube with 28 unique marker coordinates, and all 16 ledger endpoint and four standard support matches. Existing LYLINE geometry tests and the 80-block catalog checks remain unchanged.
- No new geometry, dimensions, product references or changes to the LYLINE interaction model. Interactive graphics and Mac/Windows application testing are still required; no structural certification.
