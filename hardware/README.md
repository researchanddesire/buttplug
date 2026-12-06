# Hardware BOM

`bom.csv` is the single source of truth for the product-level bill of materials.
It is edited by humans and validated by `bom-lint`. It stays at this path
because the org's BOM lint, release workflow and assembly-docs site read it here.

The assembly docs site renders this CSV into `assembly-docs/bom.md` at assemble
time. Do not commit a generated rendered table here.

Design sources live at the repository root: `boards/`, `mech/`, `cables/`,
`extra/` and `mfg/`.
