# AGENTS.md - Buttplug Compass

Guidance for agents working in this product repository.

## Documentation Ownership

- Assembly documentation lives in `assembly-docs/`.
- Developer documentation lives in `developer-docs/docs/`.
- End-user documentation lives in the separate `simple-docs` repository.
- BOM data lives in `hardware/bom.csv` and is human-owned.
- Boards (one KiCad project each) live in `boards/<name>/`, mechanical parts in
  `mech/`, harness sources in `cables/`, things designed here but never ordered
  in `extra/`, and generated manufacturing files in `mfg/` (never edit by hand).
  `hardware/` holds only `bom.csv`, at the path the org BOM tooling expects.

Do not commit generated assembly-site output to this repo. The assembly docs
aggregator renders `hardware/bom.csv` into the copied `assembly-docs/bom.md`
page at build time.

## Ohai Assembly Package

An Ohai-eligible product repo must keep these files present and non-placeholder:

- `assembly-docs/site.yml`
- `assembly-docs/nav.yml`
- `assembly-docs/index.md`
- `assembly-docs/pcb-overview.md`
- `assembly-docs/cable-harnesses.md`
- `assembly-docs/bom.md`
- `assembly-docs/assembly-guide.md`

Only add the GitHub topic `ohai-assembly-docs` after replacing all template
placeholders and passing local assembly/build checks. Never add that topic to
the `rad-project-template` repo itself.

## BOM Rules

When editing any `hardware/**/bom.csv`, follow the RAD BOM standard:

- Use the fixed 12-column header exactly.
- Use only the canonical category codes.
- Use the en dash `–` for empty values; do not leave blank cells.
- Do not hand-edit `.github/workflows/scripts/bom.schema.json`.
- Run `python .github/workflows/scripts/bom_lint.py` after BOM changes.

Full reference: https://dev.researchanddesire.com/meta/bom-standard/

Product BOMs list cable harnesses as top-level assemblies. Detailed cable BOMs
belong to Wireviz output. Link generated `.bom.tsv` artifacts from assembly
docs; do not copy child cable BOM details into `hardware/bom.csv`.

## Docs Rules

- Update `developer-docs/docs/` with code, API, integration, state-machine, or
  behavior changes.
- Update `assembly-docs/` with build steps, assembly photos, tools, hardware
  source links, and BOM page prose.
- Update `assembly-docs/cable-harnesses.md` when `cables/` gains or
  changes Wireviz sources.
- Open a change in `simple-docs` for customer-facing quick starts,
  troubleshooting, FAQs, and support content.
- Keep the rendered BOM out of developer docs and simple docs.

## Workflow

- Do not auto-commit changes unless explicitly asked.
- Author and review the product as editable FreeCAD multi-body assemblies.
  Use component bodies and linked source geometry, including KiCad StepUp PCB
  models. STL is a derived print export. Replace bounding-box fit proxies with
  models of the selected parts, with manufacturer geometry/provenance recorded.
  Use the existing UTM FreeCAD Linux VM when native macOS FreeCAD is unstable.
- The dock is deferred (2026-11-30). When it resumes, it follows
  `developer-docs/docs/assets/overmold-cradle-concept.png`: rounded clamshell,
  orange upper and dark lower shell, cream inner chamber, blue three-button
  controls, a working screen and UV-C LEDs with a hardware lid cutoff. Do not
  claim sterilization. Plastics target MJF or SLA; metal parts follow
  CNC-lathe or casting constraints.
- Keep changes reviewable and scoped to the request.
- Advance the actual EVT PCB and FreeCAD assembly directly. Keep earlier
  fixture and routing studies as reference evidence.
- Use the existing Compass doc in the R+D project Drive folder for design
  reviews and physical bench results. Identify the Git commit and the specific
  native assembly or board revision in each entry.
- Bring physical geometry decisions to the owner in chat with labeled views,
  sections or motion overlays. When a clash or fit issue could drive a layout
  change, show the current geometry, the issue and the proposed options before
  changing the accepted direction. Continue unrelated verification meanwhile.
- Do not commit `.DS_Store`, `cable-export/`, or generated cable render outputs.
- Prefer existing project patterns over new abstractions.
- If you learn lasting project-specific context, add it here.

## Current Work

Build from the latest choices. Do not bring back a superseded direction
without the owner's OK; earlier directions live in Git history, not here.

- **Source of truth for the device:** `.backplane/intent.md`
  (goal, parts, dated owner choices). Read it before any device change and
  record new owner choices there. Status and open questions:
  `developer-docs/docs/status.md`. The published site (`developer-docs/`,
  `assembly-docs/`) describes the device as built.
- **Goal (2026-11-30, cable chosen 2026-12-06):** the compact Compass charges
  and updates over an off-the-shelf 4-wire MagSafe-style magnetic cable, at
  about 2,000 devices a year: ATTEND US-4P4P-2148002 (USB-A, 3.0 mm pitch,
  N/S-keyed magnets). Its matched receptacle ATTEND 303C-C4115-30-04 sits in
  the rear cover with its face flush with the silicone, on a hand-soldered
  carrier (`boards/compass-contact-carrier/`) that the main board's spring
  contacts CT1–CT4 press on. Shared datums: `mech/magnetic-interface.json`.
  One shine-through addressable RGB LED (D91) shows status. The cable head
  must not carry a PD trigger that could ask for more than 5 V. The dock is
  deferred.
- **Board:** `boards/compass-one-board/compass-one-board.kicad_pro`, 52 × 20 mm,
  4 layers, two-sided assembly, 0.1 mm track/clearance and 0.45/0.2 mm vias.
  Edit it in KiCad. `compact_layout.py` and `build/pipeline.sh` are retired:
  they rebuild the board from an old source and would discard the hand routing.
  Keep the U6 ESP32 antenna keepout and the J3 connector facing. BQ24074
  EN1/EN2 are tied (CHG_EN1), pulled down by R94 and driven by the LSM303AGR
  INT_MAG pad for USB suspend; USB100 is the only input limit.
- **Battery:** a factory-protected 3-wire pack with its own NTC is mandatory
  (BC-PACK-EVT1-002, `one-board/PACK-RFQ.md`, 1S LiPo baseline) on J2, a
  JST SH 3-pin header. Its NTC drives the charger TS cutoff and is read on
  AIN2. J8, TH2, TH3 and the pack-guard land are gone; U8 and R43–R45 are DNP.
  Open: the SH contacts' 1 A rating against the 1.5 A load request.
- **Mechanics (`one-board/mech/`, FreeCAD):** turned metal body with the smooth
  neck-to-bulb contour and an M18×1 stub, nose cap and 24 AF thin rear nut from
  the manufacturing-layout study, CapFaceSeal O-ring, printed FlangeTray
  56 × 32 mm (its height is set by the nut's rotation well), RearCover, two
  sliding ButtonPlungers under the continuous silicone, InternalCradle and
  CradleWireGuide, and the FlangeSkin, whose ramp runs into the neck. The
  battery is in the bulb and its leads pass through the 12 mm neck bore. The
  dock face carries a raised arrow pointing toward the button end (−X, "up")
  as the compass reference. Show the owner any geometry change a clash drives
  before adopting it.
- **Firmware:** build the `evt1-one-board` profile. It has not run on hardware;
  the battery thermistor still needs the TS-shared conversion.
- **Rad app plug templates:** `developer-docs/docs/plug-templates.md`. Compass
  is secondary to the template UI; wear telemetry and Lockbox reductions stay
  disabled until wear detection is qualified.
- Keep current developer docs short and update them in place. Do not append
  revision logs or duplicate history. Earlier studies are in Git history only.
- Do not commit backups (`backup/` folders, `*-before-*` copies); Git history
  keeps earlier revisions. Publication and licenses remain pending.
