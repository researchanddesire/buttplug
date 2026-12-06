# Buttplug Compass

[Read the illustrated engineering and assembly docs](https://researchanddesire.github.io/buttplug/)

For AJ and other collaborators: start with [Project status](developer-docs/docs/status.md).

Compass is a smart plug. The device is a turned stainless steel body and nose
cap with a cast silicone flange. One 52 × 20 mm board in the flange carries the
ESP32-C3, charger, motor driver, temperature sensing, compass and an RGB status
light. A protected LiPo and the vibration motor sit in the bulb. It charges and
updates over USB through a 4-pin magnetic receptacle set flush in the flange's
silicone, using an off-the-shelf magnetic cable (ATTEND US-4P4P-2148002).

![Compass device](developer-docs/docs/assets/device/device-hero.jpg)

**Status:** EVT1 design in CAD and KiCad. The current device still needs
assembly and bench commissioning. See [Project status](developer-docs/docs/status.md).

| Start here | |
| --- | --- |
| How the device works | [developer-docs/docs/device.md](developer-docs/docs/device.md) |
| Step-by-step assembly | [assembly-docs/assembly-guide.md](assembly-docs/assembly-guide.md) |
| Metal part drawings | [developer-docs/docs/drawings.md](developer-docs/docs/drawings.md) |
| Device CAD (FreeCAD scripts, STEP) | [mech/](mech/README.md) |
| Device board (KiCad) | [boards/compass-one-board/](boards/compass-one-board/README.md) |
| Firmware | [developer-docs/docs/firmware.md](developer-docs/docs/firmware.md) |
| Requirements | [developer-docs/docs/prd.md](developer-docs/docs/prd.md) |
| Human-owned BOM | [hardware/bom.csv](hardware/bom.csv) |

## Layout

| Folder | What it holds |
| --- | --- |
| `boards/compass-one-board/` | Device PCB (KiCad), with its own footprint libraries and 3D models |
| `boards/compass-contact-carrier/` | Small carrier for the magnetic receptacle; the main board's spring contacts press on it |
| `boards/compass-cable-head/` | Custom cable head reference from before the catalog cable was chosen (not ordered) |
| `mech/` | Device mechanical parts: FreeCAD scripts, natives and STEP, plus the magnetic cable model and its inputs |
| `cables/` | WireViz harness sources |
| `extra/` | Designed here but never ordered (the inert print mockup) |
| `mfg/` | Generated manufacturing files; never edit by hand |
| `firmware/` | Device firmware (ESP32-C3) |
| `hardware/bom.csv` | Human-owned BOM, at the path the org tooling expects |
| `developer-docs/`, `assembly-docs/` | Developer site and assembly guide |

Earlier studies, the two-board EVT1, the deferred charging dock and its
firmware are in Git history.
The docs build automatically when changes land on `main`. See [developer site setup](developer-docs/README.md).

Forked from [researchanddesire/rad-project-template](https://github.com/researchanddesire/rad-project-template).
Repository: `researchanddesire/buttplug`; the local folder keeps its earlier name.
Product release and license selection remain pending. See [LICENSE](LICENSE).
