# Source files

Browse the [repository](https://github.com/researchanddesire/buttplug/tree/main) for the checked-in design sources.

Paths are repository-relative. Use native CAD and KiCad sources for changes;
reports apply only to the revision they bind.

## Device

| Subsystem | Editable source | Evidence / specification |
| --- | --- | --- |
| Integrated PCB | `boards/compass-one-board/compass-one-board.kicad_pro` | Footprints and 3D models in the same folder (`lib/`, `3dmodels/`) |
| Magnetic cable head | `boards/compass-cable-head/compass-cable-head.kicad_pro`; `mech/CompassMagneticCable*.FCStd` | `compass-magnetic-cable-fit.json`, `compass-magnetic-cable-key-trial-fit.json` |
| Status light trials | `mech/CompassStatusLightTrial.FCStd`, `CompassStatusLightTrimTrial.FCStd` | Adjacent `.fit.json` |
| Flush contact section | `mech/CompactFlushContactSection.FCStd` | `compact-flush-contact-fit.json` |
| Metal DFM study | `mech/metal-dfm/` | `README.md`, `DFM.md`, `review.json` |
| Full assembly | `mech/compass-device.FCStd` | `device-fit.json`, cutaway/open STEP exports |
| Named mechanical parts | Same `mech/` folder: `compass_datums.py` and one script/native per part | `README.md`, `body-profile.json`, `cap-seal-fit.json` |
| Pack support and wiring | `InternalCradle.FCStd`, `CradleWireGuide.FCStd`, `Internals.FCStd` in that folder | `cradle-fit.json`, `cradle-installation-fit.json`, `internals-fit.json` |
| Pack | `boards/compass-one-board/pack-spec.json` | Adjacent `PACK-RFQ.md`, BC-PACK-EVT1-002 |
| Harnesses | `cables/*.yml` (WireViz) | Generated BOMs and diagrams in `mfg/cables/` |
| Plug firmware | `firmware/` | `platformio.ini`, `main/`, `tests/` |
| Metal drawings | `developer-docs/tools/figures/make_drawings.py` | Sheets in `developer-docs/docs/assets/drawings/` (SVG, PDF, PNG) |

## Shared records

- Assembly instructions: `assembly-docs/assembly-guide.md`, also shown in this site's [assembly guide](assembly-guide.md).
- Open questions and next steps: [Project status](status.md).
- Product BOM: `hardware/bom.csv`, human-owned.
- Reviews and physical bench records: existing Compass doc in R+D Drive; identify Git, board and native assembly revisions.
- Images: every render, drawing and diagram on this site is regenerated from the CAD by the scripts in `developer-docs/tools/figures/` (see its README).

Earlier studies, the two-board EVT1 and the deferred charging dock are in Git
history.
