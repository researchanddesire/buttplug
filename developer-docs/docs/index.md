# Buttplug Compass

Compass is a smart plug. It is turned stainless steel with a soft silicone
flange. Inside are a vibration motor, a tip temperature sensor, a compass, an
RGB status light and a small battery. It charges, and talks USB, through a
4-pin magnetic receptacle set flush in the silicone of its base, using an
off-the-shelf magnetic USB cable. A clamshell
charging dock with a screen, three buttons and UV-C LEDs is designed but
deferred (Nov 30); its pages are kept for when it resumes.

![Compass device](assets/device/device-hero.jpg)

This site is the engineering documentation for the **EVT1 prototype**: how it
is built, how it works, and how to assemble one. The parts are designed but not
yet made or tested together. See [Project status](status.md) for what is done
and what is open.

## At a glance

| | Device | Charging dock (deferred) |
| --- | --- | --- |
| Size | 124 mm long, Ø37 mm bulb, Ø15 mm neck, 59 × 40 mm flange | 137 × 177 × 68 mm closed |
| Shell | Turned stainless steel body and nose cap; printed PA12 flange under cast silicone | Printed PA12 clamshell, 110° hinged lid |
| Electronics | One 52 × 20 mm four-layer board: ESP32-C3, charger, motor driver, ADC, compass | Main board, lid UI board, contact board, two UV boards, two lid sensors |
| Power | 3.7 V protected LiPo, about 230 mAh, charged by a magnetic USB cable (5 V) | USB-C in |
| Interface | Two buttons and an RGB status light under the silicone, a flush magnetic USB receptacle | 128 × 64 LCD, three buttons, USB-C to a computer |
| Sensors | Tip and battery temperature, accelerometer, magnetometer | Lid closed (Hall), UV board temperature |

## Where to start

<div class="grid cards" markdown>

- **[How the device works](device.md)**

    Exploded view, cutaway, and what each part does.

- **[Assembly guide](assembly-guide.md)**

    Step-by-step build of the device and the dock, with images.

- **[Engineering drawings](drawings.md)**

    Dimensioned drawings of the turned metal parts.

- **[Seals](seals.md)**

    How water is kept out: O-ring, bonded silicone skin, domes.

- **[Electronics](electronics.md)**

    Board layout, block diagram, connectors and pinouts.

</div>

## Repository map

| Folder | Contents |
| --- | --- |
| `boards/compass-one-board/` | Device KiCad project |
| `boards/compass-contact-carrier/` | Carrier for the magnetic receptacle |
| `boards/compass-cable-head/` | Earlier custom cable head reference (superseded by the catalog cable) |
| `mech/` | Every device CAD part as a FreeCAD script, native file and STEP |
| `cables/` | Harness definitions (WireViz) |
| `extra/` | The inert print mockup |
| `mfg/` | Generated manufacturing files |
| `firmware/` | Device firmware |
| `developer-docs/tools/figures/` | Scripts that regenerate every image and drawing on this site from the CAD |

All images on this site are renders of the CAD, not photographs.
